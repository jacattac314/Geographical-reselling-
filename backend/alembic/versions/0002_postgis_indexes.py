"""PostGIS indexes and geo trigger

Revision ID: 0002
Revises: 0001
Create Date: 2026-03-08

"""
from typing import Sequence, Union
from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Spatial index on listing geo_point
    op.execute("CREATE INDEX idx_listing_geo ON listing USING GIST(geo_point)")

    # Trigger: auto-populate geo_point from lat/lng
    op.execute("""
        CREATE OR REPLACE FUNCTION sync_listing_geo_point()
        RETURNS TRIGGER AS $$
        BEGIN
            IF NEW.location_lat IS NOT NULL AND NEW.location_lng IS NOT NULL THEN
                NEW.geo_point := ST_SetSRID(
                    ST_MakePoint(NEW.location_lng, NEW.location_lat), 4326
                )::geography;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql
    """)

    op.execute("""
        CREATE TRIGGER listing_geo_sync
        BEFORE INSERT OR UPDATE ON listing
        FOR EACH ROW EXECUTE FUNCTION sync_listing_geo_point()
    """)

    # Standard indexes
    op.execute("CREATE INDEX idx_listing_category ON listing(category_id)")
    op.execute("CREATE INDEX idx_listing_status ON listing(status)")
    op.execute("CREATE INDEX idx_listing_marketplace ON listing(marketplace_source, external_id)")
    op.execute("CREATE INDEX idx_listing_tags ON listing USING GIN(extracted_tags)")
    op.execute("CREATE INDEX idx_listing_cv_labels ON listing USING GIN(cv_labels)")
    op.execute("CREATE INDEX idx_bundle_creator ON bundle(creator_user_id)")
    op.execute("CREATE INDEX idx_bundle_item_listing ON bundle_item(listing_id)")
    op.execute("CREATE INDEX idx_message_log_user ON message_log(user_id)")
    op.execute("CREATE INDEX idx_message_log_listing ON message_log(listing_id)")
    op.execute("CREATE UNIQUE INDEX idx_user_email ON user_account(email)")


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS listing_geo_sync ON listing")
    op.execute("DROP FUNCTION IF EXISTS sync_listing_geo_point()")
    op.execute("DROP INDEX IF EXISTS idx_listing_geo")
    op.execute("DROP INDEX IF EXISTS idx_listing_category")
    op.execute("DROP INDEX IF EXISTS idx_listing_status")
    op.execute("DROP INDEX IF EXISTS idx_listing_marketplace")
    op.execute("DROP INDEX IF EXISTS idx_listing_tags")
    op.execute("DROP INDEX IF EXISTS idx_listing_cv_labels")
    op.execute("DROP INDEX IF EXISTS idx_bundle_creator")
    op.execute("DROP INDEX IF EXISTS idx_bundle_item_listing")
    op.execute("DROP INDEX IF EXISTS idx_message_log_user")
    op.execute("DROP INDEX IF EXISTS idx_message_log_listing")
    op.execute("DROP INDEX IF EXISTS idx_user_email")
