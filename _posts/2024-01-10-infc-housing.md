---
title: "Building a Neural Network to Address Canada's Housing Crisis"
description: "HousingNet, a transformer neural network for Infrastructure Canada that simulates how policy decisions could affect Canadian housing prices."
image: 
  path: /assets/images/projects/infc-housing.jpg
  thumbnail: /assets/images/projects/infc-housing.jpg
  credit:
    name: Katrina S. Fedukowski
    url: https://www.artstation.com/artwork/xJgkqE
categories:
  - Prediction
tags:
  - canada
  - housing
  - simulation
  - neural network
  - ai
  - immigration
  - supply
  - construction
last_modified_at: 2026-12-23
---

Increasingly unaffordable housing prices have become a major challenge for several developed countries, including Canada. I am leading a project to model the complex factors that contribute to these price changes using longitudinal data, enabling policy makers to understand how policy changes can impact housing prices.

# Project Overview

| **Motivation** | The factors behind high housing prices can be incredibly complex and difficult to detect due to lags from implementation to effect |
| **Model** | A transformer-based neural network (HousingNet) trained on longitudinal housing, economic and population data that enables simulating impacts of policy decisions |
| **Client** | Infrastructure Canada (INFC) |
| **Status** | In Progress |
| **Outcome** | Housing market data scraped and simulator architecture built, progress presented to INFC's Data and Analytics Directorate |

It is often claimed that the Canadian housing supply is not keeping up with population growth. Factors such as post-2016 increases in immigration are frequently cited for contributing to rising real estate prices by growing the Canadian population faster than houses can be built. Under analysis of Canada Mortgage and Housing Corporation (CMHC) data, however, this effect is not so clear-cut.

# Building HousingNet

The simulator needs a lot of housing market data, and getting it was the first hurdle. [By May 2024](https://jess-rapson.com/updates/2024-05-31-may/) I had finished scraping the bulk of it from CMHC's really non-download-friendly and JavaScript-heavy [Housing Market Information Portal](https://www03.cmhc-schl.gc.ca/hmip-pimh/en#Profile/1/1/Canada).

I also finished coding the multi-headed [transformer](https://en.wikipedia.org/wiki/Transformer_(deep_learning)) mechanism underlying the simulator, which was fun (my first time implementing a transformer!). The model takes panel data of socio-economic indicators for 27 census metropolitan areas, compresses them with [principal component analysis](https://en.wikipedia.org/wiki/Principal_component_analysis) (a way of squashing lots of correlated variables into a few), and learns to predict the New Housing Price Index.

![no-alignment]({{ '/assets/images/updates/2024/05-may/housingnet.png' | absolute_url }})
*My untested hypothesis is that there is a positive correlation between giving a model a cute name and its probability of being used.*

# Where It Stands

In May 2024 I presented everything done so far to the Data and Analytics Directorate of Infrastructure Canada. The project is still in progress.

