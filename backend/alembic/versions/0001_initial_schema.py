"""Initial schema

Revision ID: 0001
Revises:
Create Date: 2026-03-08

"""
from typing import Sequence, Union
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable PostGIS
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    # user_account
    op.execute("""
        CREATE TABLE user_account (
            id                  SERIAL PRIMARY KEY,
            name                VARCHAR(255) NOT NULL,
            email               VARCHAR(255) NOT NULL UNIQUE,
            hashed_pw           VARCHAR(255) NOT NULL,
            location_lat        DOUBLE PRECISION,
            location_lng        DOUBLE PRECISION,
            preferred_radius_km INTEGER DEFAULT 25,
            created_at          TIMESTAMPTZ DEFAULT NOW(),
            updated_at          TIMESTAMPTZ DEFAULT NOW()
        )
    """)

    # category (self-referential)
    op.execute("""
        CREATE TABLE category (
            id        SERIAL PRIMARY KEY,
            name      VARCHAR(255) NOT NULL,
            parent_id INTEGER REFERENCES category(id) ON DELETE SET NULL
        )
    """)

    # listing (using native PostGIS GEOGRAPHY column)
    op.execute("""
        CREATE TABLE listing (
            id                  SERIAL PRIMARY KEY,
            title               VARCHAR(500) NOT NULL,
            description         TEXT,
            price               NUMERIC(10,2),
            is_negotiable       BOOLEAN DEFAULT FALSE,
            location_lat        DOUBLE PRECISION,
            location_lng        DOUBLE PRECISION,
            geo_point           GEOGRAPHY(POINT, 4326),
            marketplace_source  VARCHAR(50) NOT NULL DEFAULT 'ebay',
            external_id         VARCHAR(255),
            source_url          VARCHAR(1000),
            images              JSONB DEFAULT '[]',
            category_id         INTEGER REFERENCES category(id),
            status              VARCHAR(50) DEFAULT 'active',
            extracted_tags      JSONB DEFAULT '{}',
            cv_labels           JSONB DEFAULT '[]',
            ingested_at         TIMESTAMPTZ DEFAULT NOW(),
            CONSTRAINT uq_listing_source_external UNIQUE (marketplace_source, external_id)
        )
    """)

    # bundle
    op.execute("""
        CREATE TABLE bundle (
            id               SERIAL PRIMARY KEY,
            creator_user_id  INTEGER NOT NULL REFERENCES user_account(id),
            title            VARCHAR(500) NOT NULL,
            description      TEXT,
            created_at       TIMESTAMPTZ DEFAULT NOW(),
            updated_at       TIMESTAMPTZ DEFAULT NOW(),
            estimated_value  NUMERIC(10,2),
            status           VARCHAR(50) DEFAULT 'draft'
        )
    """)

    # bundle_item
    op.execute("""
        CREATE TABLE bundle_item (
            bundle_id   INTEGER NOT NULL REFERENCES bundle(id) ON DELETE CASCADE,
            listing_id  INTEGER NOT NULL REFERENCES listing(id) ON DELETE CASCADE,
            role        VARCHAR(100),
            added_at    TIMESTAMPTZ DEFAULT NOW(),
            PRIMARY KEY (bundle_id, listing_id)
        )
    """)

    # message_log
    op.execute("""
        CREATE TABLE message_log (
            id              SERIAL PRIMARY KEY,
            user_id         INTEGER NOT NULL REFERENCES user_account(id),
            listing_id      INTEGER NOT NULL REFERENCES listing(id),
            contact_method  VARCHAR(50) DEFAULT 'sms',
            message_text    TEXT NOT NULL,
            sent_at         TIMESTAMPTZ DEFAULT NOW(),
            status          VARCHAR(50) DEFAULT 'sent',
            external_sid    VARCHAR(255)
        )
    """)

    # Seed default categories
    op.execute("""
        INSERT INTO category (name, parent_id) VALUES
        ('Furniture', NULL),
        ('Electronics', NULL),
        ('Clothing', NULL),
        ('Toys', NULL),
        ('Appliances', NULL),
        ('Sports', NULL),
        ('Books', NULL),
        ('Tools', NULL),
        ('Seating', 1),
        ('Tables', 1),
        ('Beds', 1),
        ('Storage', 1),
        ('Phones', 2),
        ('Computers', 2),
        ('Audio', 2),
        ('TVs', 2)
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS message_log CASCADE")
    op.execute("DROP TABLE IF EXISTS bundle_item CASCADE")
    op.execute("DROP TABLE IF EXISTS bundle CASCADE")
    op.execute("DROP TABLE IF EXISTS listing CASCADE")
    op.execute("DROP TABLE IF EXISTS category CASCADE")
    op.execute("DROP TABLE IF EXISTS user_account CASCADE")
