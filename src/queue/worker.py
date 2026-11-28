
from arq.connections import RedisSettings
from pymongo import AsyncMongoClient
from beanie import init_beanie

from src.config.config import config
from src.queue.task import process_document

from src.model.User import User
from src.model.conversation import Conversation
from src.model.document import UploadedDocument
from src.model.message import Message


async def startup(ctx):
    client = AsyncMongoClient(config.database_url)

    try:
        await client.admin.command("ping")

        database = client[config.database_name]

        await init_beanie(
            database=database,
            document_models=[
                User,
                UploadedDocument,
                Conversation,
                Message,
            ],
        )

        ctx["mongodb_client"] = client

        print("ARQ Worker: MongoDB connected")
        print("ARQ Worker: Beanie initialized")

    except Exception:
        await client.close()
        raise


async def shutdown(ctx):
    client = ctx.get("mongodb_client")

    if client:
        await client.close()
        print("ARQ Worker: MongoDB connection closed")


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(config.REDIS_URL)

    functions = [process_document]

    on_startup = startup
    on_shutdown = shutdown

    max_jobs = 1
    job_timeout = 600
