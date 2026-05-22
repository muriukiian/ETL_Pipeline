
import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm



dtype={
    "VendorID":"float64",
    "passenger_count":"float64",
    "trip_distance":"float64",
    "RatecodeID":"float64",
    "store_and_fwd_flag":"string",
    "PULocationID":"int64",
    "DOLocationID":"int64",
    "payment_type":"float64",
    "fare_amount":"float64",
    "extra":"float64",
    "mta_tax":"float64",
    "tip_amount":"float64",
    "tolls_amount":"float64",
    "improvement_surcharge":"float64",
    "total_amount":"float64",
    "congestion_charge":"float64"
}
parse_dates=[
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]



def ingest_data(
    year: int,
    month: str,
    chunksize: int,
    target_table: str,
    pg_user: str,
    pg_pass: str,
    pg_host: str,
    pg_port: int,
    pg_db: str,
):
    prefix='https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow'
    suffix = f'/yellow_tripdata_{year}-{month}.csv.gz'
    url = f'{prefix}{suffix}'

    df = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunksize,
    )
    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

    first_chunk = True
    for df_iter in tqdm(df):
        if first_chunk:
            df_iter.head(0).to_sql(name=target_table, con=engine, if_exists="replace")
            first_chunk = False

        df_iter.to_sql(name=target_table, con=engine, if_exists="append")


@click.command()
@click.option("--year", default=2021, show_default=True, help="Year of the taxi data file to ingest.")
@click.option("--month", default="01", show_default=True, help="Month of the taxi data file to ingest.")
@click.option("--chunksize", default=100000, show_default=True, help="Number of rows to read per chunk.")
@click.option("--target-table", default="taxi_data", show_default=True, help="Target PostgreSQL table name.")
@click.option("--pg-user", default="admin", show_default=True, help="PostgreSQL user name.")
@click.option("--pg-pass", default="root", show_default=True, help="PostgreSQL password.")
@click.option("--pg-host", default="postgresdb", show_default=True, help="PostgreSQL host.")
@click.option("--pg-port", default=5432, show_default=True, help="PostgreSQL port.")
@click.option("--pg-db", default="taxi_db", show_default=True, help="PostgreSQL database name.")
def cli(
    year: int,
    month: str,
    chunksize: int,
    target_table: str,
    pg_user: str,
    pg_pass: str,
    pg_host: str,
    pg_port: int,
    pg_db: str,
):
    ingest_data(
        year=year,
        month=month,
        chunksize=chunksize,
        target_table=target_table,
        pg_user=pg_user,
        pg_pass=pg_pass,
        pg_host=pg_host,
        pg_port=pg_port,
        pg_db=pg_db,
    )


if __name__ == '__main__':
    cli()