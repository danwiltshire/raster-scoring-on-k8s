import rasterio
from celery import Celery
from celery.utils.log import get_task_logger

from raster_scoring.config import settings

logger = get_task_logger(__name__)

app = Celery(
    main="tasks",
    broker=f"redis://:{settings.redis_password}@{settings.redis_host}:{settings.redis_port}/{settings.redis_broker_database}",
    backend=f"redis://:{settings.redis_password}@{settings.redis_host}:{settings.redis_port}/{settings.redis_backend_database}",
)


@app.task
def sample_raster(points: list[dict]) -> list[dict]:
    """Sample raster values at the given lon/lat coordinates.

    Args:
        points: list of {"id": int, "lat": float, "lon": float}

    Returns:
        list of {"id": int, "value": float | None}
    """
    logger.info("Scoring %s points", len(points))

    with rasterio.open(settings.raster_path) as src:
        coords = [(p["lon"], p["lat"]) for p in points]
        nodata = src.nodata
        results = []

        for p, pixel in zip(points, src.sample(coords)):
            raw = float(pixel[0])
            results.append(
                {
                    "id": p["id"],
                    "value": None if (nodata is not None and raw == nodata) else raw,
                }
            )

    return results
