\set ON_ERROR_STOP on
CALL analytics.refresh_customer_360();
DO $$
DECLARE customer_count bigint; duplicate_count bigint; negative_ltv bigint; cube_count bigint;
BEGIN
  SELECT count(*) INTO customer_count FROM analytics.customer_360;
  SELECT count(*) - count(DISTINCT customer_id) INTO duplicate_count FROM analytics.customer_360;
  SELECT count(*) INTO negative_ltv FROM analytics.customer_360 WHERE lifetime_value < 0;
  SELECT count(*) INTO cube_count FROM analytics.crm_cube;
  IF customer_count = 0 OR duplicate_count <> 0 OR negative_ltv <> 0 OR cube_count = 0 THEN
    RAISE EXCEPTION 'Analytics validation failed: customers %, duplicates %, negative %, cube %',
      customer_count, duplicate_count, negative_ltv, cube_count;
  END IF;
  RAISE NOTICE 'SMARTCRM_ANALYTICS customers=% duplicates=% negative_ltv=% cube_rows=%',
    customer_count, duplicate_count, negative_ltv, cube_count;
END $$;
