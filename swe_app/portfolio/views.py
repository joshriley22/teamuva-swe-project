# Source / AI Citation
# Description: getting safe finance stock data for the dashboard and model it into a graph
# AI Use: Generated with Claude (Anthropic) on 2026-04-27.
#   Prompt Summary: "Safe api with stock data to use for the dashboard? How would I model that data into a graph?"
# Notes: Chose Yahoo Finance because built in Python library; adjusted the API to fit into dashboard

import yfinance as yf
from decimal import Decimal

from django.contrib import messages
from django.shortcuts import render, redirect

from portfolio.models import Holding
import json


def portfolio(request):

    holdings = Holding.objects.filter(user=request.user)
    portfolio_data = []
    total_value = 0
    total_cost = 0
    chart_data = {}

    if not holdings:
        ticker = yf.Ticker("^GSPC")
        history = ticker.history(period="1mo")
        chart_data["^GSPC"] = {
            "labels": [d.strftime("%b %d") for d in history.index],
            "prices": [round(float(p),2) for p in history["Close"]]
        }
        current_price = ticker.history(period="1d", interval="1mo")
        current_value = 0
        cost_basis = 0
        gain_loss = 0
        gain_loss_pct = 0
        total_value = 0
        total_cost = 0

        context = {
            "portfolio": [],
            "total_value": 0,
            "total_gain_loss": 0,
            "total_gain_loss_pct": 0,
            "chart_data": json.dumps(chart_data),

        }



        return render(request, "users/portfolio.html",context)

    for holding in holdings:
        ticker = yf.Ticker(holding.ticker)
        history = ticker.history(period="1mo")
        labels = [d.strftime("%b %d") for d in history.index]
        prices = [round(float(p), 2) for p in history["Close"]]
        chart_data[holding.ticker] = {
            "labels": labels,
            "prices": prices,
        }
        current_price = round(float(ticker.history(period="1d")["Close"].iloc[-1]),2)
        current_value = current_price*float(holding.shares)
        cost_basis = float(holding.avg_cost) * float(holding.shares)
        gain_loss = current_value - cost_basis
        gain_loss_pct = round((gain_loss / cost_basis) * 100, 2) if cost_basis > 0 else 0
        total_value += current_value
        total_cost += cost_basis

        portfolio_data.append({
            "ticker": holding.ticker,
            "shares": holding.shares,
            "avg_cost": holding.avg_cost,
            "current_price": current_price,
            "current_value": round(current_value,2),
            "gain_loss": round(gain_loss,2),
            "gain_loss_pct": gain_loss_pct,
        })

    context = {
        "portfolio": portfolio_data,
        "total_value": round(total_value,2),
        "total_gain_loss": round(total_value - total_cost),
        "total_gain_loss_pct": round((total_value - total_cost) / total_cost * 100 ) if total_cost > 0 else 0,
        "chart_data": json.dumps(chart_data),
    }


    return render(request, "users/portfolio.html",context)

def add_holding(request):
    if request.method != "POST":
        return render(request, "users/portfolio.html")

    current_user = request.user
    short_name = request.POST.get("short_name", "").upper().strip()
    shares = request.POST.get("shares")
    if not short_name:
        messages.error(request, "Please enter a ticker symbol.")
        return redirect("portfolio")
    if yf.Ticker(short_name).history(period="1mo").empty:
        messages.error(request, "Invalid ticker symbol. Yahoo Finance short names only.")
        return redirect("portfolio")
    try:
        shares = int(shares)
    except (TypeError, ValueError):
        messages.error(request, "Shares must be a valid whole number.")
        return redirect("portfolio")

    if shares < 1:
        messages.error(request, "Shares must be greater than 0.")
        return redirect("portfolio")
    ticker = yf.Ticker(short_name)
    avg_cost = round(float(ticker.history(period="1d")["Close"].iloc[-1]),2)

    if Holding.objects.filter(user=current_user, ticker=short_name).first():
        curr_holding = Holding.objects.get(user=current_user, ticker=short_name)
        curr_holding.shares += shares
        curr_holding.avg_cost = avg_cost
        curr_holding.save()
        return redirect("portfolio")
    holding = Holding.objects.create(user=current_user, ticker=short_name, shares=shares, avg_cost=avg_cost)
    holding.save()
    return redirect("portfolio")

def remove_holding(request):
    if request.method != "POST":
        return render(request, "users/portfolio.html")
    current_user = request.user
    short_name = request.POST.get("short_name", "").upper().strip()
    if not short_name:
        messages.error(request, "Please enter a ticker symbol.")
        return redirect("portfolio")
    holdings = Holding.objects.filter(user=current_user, ticker=short_name)
    if not holdings.exists():
        messages.error(request, f"{short_name} is not in your watchlist.")
        return redirect("portfolio")
    for holding in holdings:
        holding.delete()
    return redirect("portfolio")

def clear_watchlist(request):
    if request.method != "POST":
        return render(request, "users/portfolio.html")

    current_user = request.user
    holdings = Holding.objects.filter(user=current_user)
    for holding in holdings:
        holding.delete()
    return redirect("portfolio")

