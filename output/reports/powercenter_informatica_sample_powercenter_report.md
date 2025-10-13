# PowerCenter Conversion Report for `powercenter_informatica_sample.xml`

## XML Assets
- Sources: **1**
- Targets: **4**
- Transformations: **12**

## dbt Models
- Source models (`stg_`): **1**
- Transformation models (`int_`): **12**
- Target models (`mart_`): **4**

## Transformation Mappings
- **agg_REMOVE_DUPS** _(type: Aggregator)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_agg_remove_dups.sql`
- **lkp_COMMUNICATION_CHANNEL** _(type: Lookup Procedure)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_lkp_communication_channel.sql`
- **exp_INS_UPD** _(type: Expression)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_exp_ins_upd.sql`
- **exp_TIMESTAMP1** _(type: Expression)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_exp_timestamp1.sql`
- **sql_CLIENT_ID** _(type: Custom Transformation)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_sql_client_id.sql`
- **upd_CLIENT** _(type: Update Strategy)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_upd_client.sql`
- **lkp_CLIENT** _(type: Lookup Procedure)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_lkp_client.sql`
- **exp_CHANNEL_ID** _(type: Expression)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_exp_channel_id.sql`
- **srt_EMAIL_ID** _(type: Sorter)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_srt_email_id.sql`
- **rtr_VAL_INVAL_GRPS** _(type: Router)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_rtr_val_inval_grps.sql`
- **rtr_INS_UPD** _(type: Router)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_rtr_ins_upd.sql`
- **sq_STG_BROKER_GEN** _(type: Source Qualifier)_ → `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models/int_sq_stg_broker_gen.sql`

**Models directory inspected:** `/var/folders/1f/40x4y6jj50j__sh4662_d5r40000gn/T/inftodbt/0e140a06-8d1b-4661-adfb-a0154cb0233f/output/models`