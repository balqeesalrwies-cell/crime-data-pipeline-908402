from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window


def main():
    spark = SparkSession.builder.appName("CrimeCleanJob").getOrCreate()

    raw_crime_path = "/content/raw/Crime_Data_from_2020_to_Present.csv"
    raw_lookup_path = "/content/raw/area_lookup.json"
    raw_policy_path = "/content/raw/severity_policy.csv"
    clean_output_path = "/content/clean/crime_clean.parquet"
    bad_rows_output_path = "/content/clean/bad_rows.parquet"

    crime_df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(raw_crime_path)
    )
    lookup_df = spark.read.option("multiLine", True).json(raw_lookup_path)
    policy_df = spark.read.option("header", True).option("inferSchema", True).csv(raw_policy_path)

    df = (
        crime_df
        .withColumnRenamed("DR_NO", "crime_id")
        .withColumnRenamed("DATE OCC", "crime_date_raw")
        .withColumnRenamed("TIME OCC", "time_occ_raw")
        .withColumnRenamed("AREA", "area_code")
        .withColumnRenamed("AREA NAME", "city")
        .withColumnRenamed("Crm Cd Desc", "crime_type")
        .withColumnRenamed("LAT", "latitude")
        .withColumnRenamed("LON", "longitude")
        .withColumnRenamed("Vict Age", "victim_age")
    )

    df = df.join(
        lookup_df.select(
            F.col("area_code").cast("int").alias("lookup_area_code"),
            F.col("region").alias("region_name"),
        ),
        F.col("area_code").cast("int") == F.col("lookup_area_code"),
        "left",
    ).drop("lookup_area_code")

    df = (
        df
        .withColumn("crime_id", F.trim(F.col("crime_id").cast("string")))
        .withColumn(
            "crime_date",
            F.coalesce(
                F.to_date(F.col("crime_date_raw"), "MM/dd/yyyy hh:mm:ss a"),
                F.to_date(F.col("crime_date_raw"), "MM/dd/yyyy HH:mm:ss"),
                F.to_date(F.col("crime_date_raw"), "yyyy-MM-dd"),
            ),
        )
        .withColumn(
            "TIME_OCC",
            F.lpad(F.regexp_replace(F.trim(F.col("time_occ_raw").cast("string")), r"\.0$", ""), 4, "0"),
        )
        .withColumn(
            "occ_hour",
            F.when(F.col("TIME_OCC").rlike(r"^\d{4}$"), F.substring("TIME_OCC", 1, 2).cast("int")),
        )
        .withColumn("latitude", F.col("latitude").cast("double"))
        .withColumn("longitude", F.col("longitude").cast("double"))
        .withColumn("victim_age", F.col("victim_age").cast("int"))
    )

    win_id = Window.partitionBy("crime_id")
    win_full = Window.partitionBy("crime_id", "crime_date", "city", "crime_type")

    df_checked = (
        df
        .withColumn("id_count", F.count("*").over(win_id))
        .withColumn("full_dup_count", F.count("*").over(win_full))
        .withColumn(
            "reasons_list",
            F.split(
                F.trim(
                    F.concat_ws(
                        " | ",
                        F.when(F.col("crime_id").isNull() | (F.col("crime_id") == ""), F.lit("R1_MISSING_CRIME_ID")).otherwise(F.lit("")),
                        F.when(F.col("id_count") > 1, F.lit("R1_DUPLICATE_CRIME_ID")).otherwise(F.lit("")),
                        F.when(F.col("crime_date").isNull(), F.lit("R2_MISSING_DATE")).otherwise(F.lit("")),
                        F.when(F.col("crime_type").isNull() | (F.trim(F.col("crime_type")) == ""), F.lit("R3_MISSING_TYPE")).otherwise(F.lit("")),
                        F.when(F.col("city").isNull() | (F.trim(F.col("city")) == ""), F.lit("R4_MISSING_CITY")).otherwise(F.lit("")),
                        F.when(
                            F.col("latitude").isNull()
                            | F.col("longitude").isNull()
                            | (F.col("latitude") == 0)
                            | (F.col("longitude") == 0)
                            | (~F.col("latitude").between(-90, 90))
                            | (~F.col("longitude").between(-180, 180)),
                            F.lit("R5_INVALID_COORDS"),
                        ).otherwise(F.lit("")),
                        F.when(F.col("full_dup_count") > 1, F.lit("R6_DUPLICATE_RECORD")).otherwise(F.lit("")),
                        F.when((F.col("crime_date") < F.lit("2020-01-01")) | (F.col("crime_date") > F.current_date()), F.lit("R7_DATE_OUT_OF_RANGE")).otherwise(F.lit("")),
                        F.when(F.col("victim_age").isNull() | (F.col("victim_age") < 0) | (F.col("victim_age") > 120), F.lit("R8_INVALID_VICTIM_AGE")).otherwise(F.lit("")),
                    )
                ),
                r"\s*\|\s*",
            ),
        )
        .withColumn(
            "reject_reason",
            F.regexp_replace(
                F.concat_ws(" | ", F.expr("filter(reasons_list, x -> x != '')")),
                r"^\s*\|\s*|\s*\|\s*$",
                "",
            ),
        )
    )

    bad_rows_df = (
        df_checked
        .filter(F.col("reject_reason") != "")
        .drop("id_count", "full_dup_count", "reasons_list")
    )

    clean_df = (
        df_checked
        .filter(F.col("reject_reason") == "")
        .withColumn("year_month", F.date_format("crime_date", "yyyy-MM"))
        .withColumn(
            "severity_flag",
            F.when(
                F.lower(F.col("crime_type")).rlike(
                    "homicide|rape|kidnapping|shoot|assault with deadly|aggravated assault|arson|weapon|manslaughter|sexual assault|lewd"
                ),
                F.lit("HIGH"),
            )
            .when(
                F.lower(F.col("crime_type")).rlike(
                    "robbery|burglary|battery|theft from motor|stolen vehicle|extortion|threat|intimate partner"
                ),
                F.lit("MEDIUM"),
            )
            .otherwise(F.lit("LOW")),
        )
        .join(policy_df, on="severity_flag", how="left")
        .select(
            "crime_id",
            "crime_date",
            "TIME_OCC",
            "occ_hour",
            "city",
            "region_name",
            "crime_type",
            "latitude",
            "longitude",
            "victim_age",
            "year_month",
            "severity_flag",
            "priority_level",
            "sla_hours",
        )
    )

    raw_count = crime_df.count()
    clean_count = clean_df.count()
    bad_count = bad_rows_df.count()

    clean_df.write.mode("overwrite").parquet(clean_output_path)
    bad_rows_df.write.mode("overwrite").parquet(bad_rows_output_path)

    print("Raw count:", raw_count)
    print("Clean count:", clean_count)
    print("Bad rows count:", bad_count)
    spark.stop()


if __name__ == "__main__":
    main()
if __name__ == "__main__":
    main()
