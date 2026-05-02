# Source / AI Citation
# Description: getting safe finance stock data for the dashboard
# AI Use: Generated with Claude (Anthropic) on 2026-04-27.
#   Prompt Summary: "Safe api with stock data to use for the dashboard."
# Notes: Chose Yahoo Finance because built in Python library; adjusted the API to fit into dashboard
from django.db import models

from users.models import User


class Holding(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    ticker = models.CharField(max_length=100)
    shares = models.DecimalField(max_digits=10, decimal_places=4)
    avg_cost = models.DecimalField(max_digits=10, decimal_places=4)

    def __str__(self):
        return self.ticker