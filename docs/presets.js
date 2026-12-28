const presets={
  "product": {
    "project": "demo-product",
    "currency": "USD",
    "unit": "box",
    "price": 50,
    "fee_pct": 10,
    "variable": [
      {
        "label": "Production",
        "cost": 18
      },
      {
        "label": "Delivery",
        "cost": 2
      }
    ],
    "fixed_monthly": [
      {
        "label": "Team",
        "cost": 10000
      }
    ],
    "startup": [
      {
        "label": "Tooling",
        "cost": 5000
      }
    ],
    "days_per_month": 20,
    "plan_per_day": 40,
    "capacity_per_day": 60,
    "opening_inventory": 14400,
    "budget": 16000,
    "model": "product",
    "prepaid_cost_per_unit": 18
  },
  "saas": {
    "project": "demo-saas",
    "currency": "USD",
    "unit": "subscriber-month",
    "price": 45,
    "fee_pct": 0,
    "variable": [
      {
        "label": "Hosting",
        "cost": 6
      }
    ],
    "fixed_monthly": [
      {
        "label": "Team",
        "cost": 10000
      }
    ],
    "startup": [
      {
        "label": "Tooling",
        "cost": 5000
      }
    ],
    "days_per_month": 30,
    "plan_per_day": 2,
    "capacity_per_day": 1200,
    "budget": 35000,
    "model": "saas",
    "acquiring_pct": 2,
    "cac": 85,
    "churn_pct": 5,
    "initial_customers": 30,
    "conversion_pct": 3
  },
  "agency": {
    "project": "demo-agency",
    "currency": "USD",
    "unit": "project",
    "price": 3200,
    "fee_pct": 0,
    "variable": [
      {
        "label": "Delivery team",
        "cost": 750
      }
    ],
    "fixed_monthly": [
      {
        "label": "Team",
        "cost": 10000
      }
    ],
    "startup": [
      {
        "label": "Tooling",
        "cost": 5000
      }
    ],
    "days_per_month": 20,
    "plan_per_day": 0.3,
    "capacity_per_day": 0.4,
    "budget": 20000,
    "model": "agency",
    "profit_tax_pct": 15,
    "acquiring_pct": 2,
    "cac": 300
  },
  "marketplace": {
    "project": "demo-marketplace",
    "currency": "USD",
    "unit": "shipment",
    "price": 65,
    "fee_pct": 16,
    "variable": [
      {
        "label": "Production",
        "cost": 18
      },
      {
        "label": "Delivery",
        "cost": 2
      }
    ],
    "fixed_monthly": [
      {
        "label": "Team",
        "cost": 10000
      }
    ],
    "startup": [
      {
        "label": "Tooling",
        "cost": 5000
      }
    ],
    "days_per_month": 20,
    "plan_per_day": 40,
    "capacity_per_day": 60,
    "opening_inventory": 12600,
    "budget": 24500,
    "model": "marketplace",
    "prepaid_cost_per_unit": 18,
    "return_pct": 12,
    "return_cost": 5,
    "defect_pct": 3,
    "turnover_tax_pct": 4,
    "acquiring_pct": 2,
    "cac": 6,
    "conversion_pct": 4
  }
};
const sample="too_cheap,cheap,expensive,too_expensive\n12,20,35,49\n15,23,38,53\n19,28,40,55\n20,32,44,58\n23,34,47,59\n25,37,48,63\n28,39,51,64\n30,42,54,68\n34,45,58,72\n38,48,60,75";
