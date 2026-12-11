#!/bin/bash
sqlite3 /opt/prodbreak/orders.db < /opt/prodbreak/migrations/002_add_discount.sql
