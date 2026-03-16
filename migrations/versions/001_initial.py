"""initial: prices table"""
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from alembic import op

revision = "001"
down_revision = None

def upgrade():
    op.create_table(
        "prices",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("ticker", sa.String(20), index=True, nullable=False),
        sa.Column("price", sa.Float, nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_prices_ticker_timestamp", "prices", ["ticker", "timestamp"])

def downgrade():
    op.drop_index("ix_prices_ticker_timestamp")
    op.drop_table("prices")
