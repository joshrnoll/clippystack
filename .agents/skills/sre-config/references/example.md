# sre-config example

This example is not config. Empty means not configured. Do not fill this file in. Copy the shape outside the repository when you want a real config file.

```yaml
# sre-config
# This example is not config. Empty means not configured.

github.orgs: []
linear.teams: []
slack.alert_channels: []
slack.customer_channels: []
slack.incident_channels: []
test_workloads: []
pagerduty.services: []
elasticsearch.environments:
  - role: production
    name: ""
  - role: staging
    name: ""
notion.investigations:
  url: ""
  database_id: ""
  data_source_id: ""
notion.config_page: ""
charts.root: ""
```
