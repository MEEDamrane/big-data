CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE SCHEMA IF NOT EXISTS crm;

CREATE TYPE crm.data_origin AS ENUM ('OLIST_REAL', 'SYNTHETIC');
CREATE TYPE crm.order_status AS ENUM ('created','approved','invoiced','processing','shipped','delivered','unavailable','canceled');
CREATE TYPE crm.lead_status AS ENUM ('new','qualified','contacted','converted','lost');
CREATE TYPE crm.opportunity_stage AS ENUM ('prospecting','qualification','proposal','negotiation','won','lost');
CREATE TYPE crm.ticket_status AS ENUM ('open','in_progress','resolved','closed');

CREATE TABLE crm.customers (
    customer_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    external_customer_id TEXT UNIQUE,
    customer_unique_id TEXT NOT NULL UNIQUE,
    city TEXT,
    state CHAR(2),
    zip_code_prefix TEXT,
    email_hash TEXT,
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE crm.accounts (
    account_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_name TEXT NOT NULL,
    account_type TEXT NOT NULL CHECK (account_type IN ('customer','seller','partner')),
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE crm.contacts (
    contact_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id UUID REFERENCES crm.accounts(account_id) ON DELETE CASCADE,
    customer_id UUID REFERENCES crm.customers(customer_id) ON DELETE SET NULL,
    display_name TEXT,
    email_hash TEXT,
    role TEXT,
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (account_id IS NOT NULL OR customer_id IS NOT NULL)
);

CREATE TABLE crm.sellers (
    seller_id TEXT PRIMARY KEY,
    city TEXT,
    state CHAR(2),
    zip_code_prefix TEXT,
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE crm.products (
    product_id TEXT PRIMARY KEY,
    category_name TEXT,
    category_name_english TEXT,
    weight_g NUMERIC(12,2) CHECK (weight_g IS NULL OR weight_g >= 0),
    length_cm NUMERIC(10,2) CHECK (length_cm IS NULL OR length_cm >= 0),
    height_cm NUMERIC(10,2) CHECK (height_cm IS NULL OR height_cm >= 0),
    width_cm NUMERIC(10,2) CHECK (width_cm IS NULL OR width_cm >= 0),
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE crm.orders (
    order_id TEXT PRIMARY KEY,
    customer_id UUID NOT NULL REFERENCES crm.customers(customer_id),
    status crm.order_status NOT NULL,
    purchased_at TIMESTAMPTZ NOT NULL,
    approved_at TIMESTAMPTZ,
    delivered_carrier_at TIMESTAMPTZ,
    delivered_customer_at TIMESTAMPTZ,
    estimated_delivery_at TIMESTAMPTZ,
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (approved_at IS NULL OR approved_at >= purchased_at)
);

CREATE TABLE crm.order_items (
    order_id TEXT NOT NULL REFERENCES crm.orders(order_id) ON DELETE CASCADE,
    order_item_id INTEGER NOT NULL CHECK (order_item_id > 0),
    product_id TEXT NOT NULL REFERENCES crm.products(product_id),
    seller_id TEXT NOT NULL REFERENCES crm.sellers(seller_id),
    shipping_limit_at TIMESTAMPTZ,
    price NUMERIC(14,2) NOT NULL CHECK (price >= 0),
    freight_value NUMERIC(14,2) NOT NULL CHECK (freight_value >= 0),
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (order_id, order_item_id)
);

CREATE TABLE crm.payments (
    order_id TEXT NOT NULL REFERENCES crm.orders(order_id) ON DELETE CASCADE,
    payment_sequential INTEGER NOT NULL CHECK (payment_sequential > 0),
    payment_type TEXT NOT NULL,
    installments INTEGER NOT NULL CHECK (installments >= 0),
    payment_value NUMERIC(14,2) NOT NULL CHECK (payment_value >= 0),
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (order_id, payment_sequential)
);

CREATE TABLE crm.reviews (
    review_id TEXT NOT NULL,
    order_id TEXT NOT NULL REFERENCES crm.orders(order_id) ON DELETE CASCADE,
    score SMALLINT NOT NULL CHECK (score BETWEEN 1 AND 5),
    title TEXT,
    message TEXT,
    created_at_source TIMESTAMPTZ,
    answered_at TIMESTAMPTZ,
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (review_id, order_id)
);

CREATE TABLE crm.leads (
    lead_id TEXT PRIMARY KEY,
    source_channel TEXT,
    status crm.lead_status NOT NULL,
    acquired_at TIMESTAMPTZ NOT NULL,
    seller_prospect BOOLEAN NOT NULL DEFAULT true,
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE crm.opportunities (
    opportunity_id TEXT PRIMARY KEY,
    lead_id TEXT REFERENCES crm.leads(lead_id),
    account_id UUID REFERENCES crm.accounts(account_id),
    stage crm.opportunity_stage NOT NULL,
    expected_value NUMERIC(14,2) CHECK (expected_value IS NULL OR expected_value >= 0),
    probability NUMERIC(5,4) CHECK (probability BETWEEN 0 AND 1),
    opened_at TIMESTAMPTZ NOT NULL,
    closed_at TIMESTAMPTZ,
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE crm.campaigns (
    campaign_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    channel TEXT NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    ends_at TIMESTAMPTZ,
    budget_brl NUMERIC(14,2) CHECK (budget_brl IS NULL OR budget_brl >= 0),
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE crm.interactions (
    interaction_id TEXT PRIMARY KEY,
    customer_id UUID REFERENCES crm.customers(customer_id) ON DELETE CASCADE,
    lead_id TEXT REFERENCES crm.leads(lead_id) ON DELETE CASCADE,
    campaign_id TEXT REFERENCES crm.campaigns(campaign_id) ON DELETE SET NULL,
    channel TEXT NOT NULL,
    interaction_type TEXT NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL,
    sentiment NUMERIC(5,4) CHECK (sentiment IS NULL OR sentiment BETWEEN -1 AND 1),
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (customer_id IS NOT NULL OR lead_id IS NOT NULL)
);

CREATE TABLE crm.support_tickets (
    ticket_id TEXT PRIMARY KEY,
    customer_id UUID NOT NULL REFERENCES crm.customers(customer_id) ON DELETE CASCADE,
    order_id TEXT REFERENCES crm.orders(order_id) ON DELETE SET NULL,
    category TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('low','medium','high','critical')),
    status crm.ticket_status NOT NULL,
    opened_at TIMESTAMPTZ NOT NULL,
    resolved_at TIMESTAMPTZ,
    origin crm.data_origin NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_customers_unique ON crm.customers(customer_unique_id);
CREATE INDEX idx_orders_customer_date ON crm.orders(customer_id, purchased_at DESC);
CREATE INDEX idx_orders_status ON crm.orders(status);
CREATE INDEX idx_items_product ON crm.order_items(product_id);
CREATE INDEX idx_items_seller ON crm.order_items(seller_id);
CREATE INDEX idx_reviews_order ON crm.reviews(order_id);
CREATE INDEX idx_interactions_customer_date ON crm.interactions(customer_id, occurred_at DESC);
CREATE INDEX idx_tickets_customer_status ON crm.support_tickets(customer_id, status);
CREATE INDEX idx_opportunities_stage ON crm.opportunities(stage);

CREATE OR REPLACE FUNCTION crm.touch_updated_at() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at = now(); RETURN NEW; END $$;

DO $$
DECLARE table_name TEXT;
BEGIN
  FOREACH table_name IN ARRAY ARRAY['customers','accounts','contacts','sellers','products','orders','order_items','payments','reviews','leads','opportunities','campaigns','interactions','support_tickets']
  LOOP
    EXECUTE format('DROP TRIGGER IF EXISTS trg_touch_updated_at ON crm.%I', table_name);
    EXECUTE format('CREATE TRIGGER trg_touch_updated_at BEFORE UPDATE ON crm.%I FOR EACH ROW EXECUTE FUNCTION crm.touch_updated_at()', table_name);
  END LOOP;
END $$;

