---
title: "Automating Typhoon Detection with StormSpyder"
image: 
  path: /assets/images/projects/automating-typhoon-detection.jpg
  thumbnail: /assets/images/projects/automating-typhoon-detection.jpg
  credit:
    name: Shoonyah
    url: https://www.artstation.com/artwork/lDqAxe
categories:
  - Automation
tags:
  - typhoon
  - stormspyder
  - web scraping
  - selenium
  - weather
  - ecmwf
  
last_modified_at: 2026-12-23
---

I developed a web-scraping tool to access the latest tropical storm forecasts from the European Centre for Medium-Range Weather Forecasts (ECMWF), detecting strike probabilities for tropical storms, tropical cyclones, and hurricanes up to nine days in advance. Results are emailed daily to key scientists at the FCDO.

# Project Overview

| **Motivation** | Tropical storm forecasts produced by the ECMWF do not provide a concise summary of active threats to populations, making it difficult for humanitarian agencies to quickly respond to forecasted events |
| **Automation** | Deployed automation on AWS EC2 instance to execute remotely |
| **Client** | Foreign, Commonwealth, and Development Office (FCDO) |
| **Status** | Complete |
| **Outcome** | Fully automated daily storm alerts for FCDO scientists, increased lead time for producing global Flood Bulletins |

A few months before this project, I wrote a report for the [Foreign, Commonwealth and Development Office](https://www.gov.uk/government/organisations/foreign-commonwealth-development-office) (FCDO) on the use of AI in flood forecasting, which seemed to be really well received. I was asked to do some follow-up work on some of my recommendations, specifically [building a web scraper to automate the detection of typhoons](https://jess-rapson.com/updates/2024-05-31-may/), improving their Flood Early Warning system. This has nothing to do with AI, but I had identified it in the report as low-hanging fruit for the FCDO.

So, two days of focused programming later, I finished StormSpyder.

![no-alignment]({{ '/assets/images/updates/2024/may/stormspyder.png' | absolute_url }})
*"Spider" is a name commonly given to web crawlers.*

# The Problem

![no-alignment]({{ '/assets/images/projects/automating-typhoon-detection/title-card.png' | absolute_url }})
*StormSpyder: storm forecasts in, a short list of who's at risk out.*

StormSpyder is a web scraping tool designed to access the latest tropical storm data from the European Centre for Medium-Range Weather Forecasts (ECMWF), detecting strike probabilities for tropical storms, tropical cyclones, and hurricanes up to nine days in advance. This information is then cross-referenced with a 2.5km resolution population map, producing calculations of the expected impact of the storm event on local populations. Results are then emailed to key parties on the StormSpyder mailing list.

The ECMWF's forecasts are excellent, but they don't provide a concise summary of active threats to populations, which makes it difficult for humanitarian agencies to respond quickly to forecasted events. This tool is intended for use by humanitarian and global development agencies to provide a concise summary of storm events which might merit humanitarian response.

# How It Works

StormSpyder scrapes the [ECMWF tropical storm genesis website](https://charts.ecmwf.int/products/medium-tc-genesis?base_time=202406200000&layer_name=genesis_ts&projection=opencharts_global&valid_time=202406230000) for daily nine-day forecasts of tropical storms, tropical cyclones, and hurricanes. The free version of these forecasts is only available as an image. StormSpyder digitises these images by georeferencing the map with a real-world map of the same cylindrical projection. It then detects coloured pixels indicating forecast probabilities of the storm events. 

![no-alignment]({{ '/assets/images/projects/automating-typhoon-detection/website.png' | absolute_url }})
*The ECMWF tropical storm genesis charts: free, detailed and only available as an image.*

These strike probabilities are then intersected with a 2.5km resolution gridded population map to calculate the expected number of people impacted by the storm events (equal to the forecasted probabilities multiplied by the population in the regions that intersect with the forecasted storm).

![no-alignment]({{ '/assets/images/projects/automating-typhoon-detection/gridded-pop-map.png' | absolute_url }})
*The gridded population map the strike probabilities are intersected with.*

The names of the countries that are affected by each forecasted storm are also extracted, using a global administrative boundaries map.

![no-alignment]({{ '/assets/images/projects/automating-typhoon-detection/country-map.png' | absolute_url }})
*Administrative boundaries, used to name the countries in each storm's path.*

StormSpyder runs on an [Amazon Elastic Compute Cloud](https://aws.amazon.com/ec2/) (EC2) instance and issues storm alerts via email every morning at 6.00 GMT. [Deploying it there](https://jess-rapson.com/updates/2024-06-29-june/), something I'd always wanted to try, means the tool executes remotely and automatically on a regular basis: it's implemented and fully automated, requiring no further input from me (besides fixing a few bugs here and there).

# Information Contained in the Alert

StormSpyder alerts report the expected impact of every ECMWF-forecast storm on the local population, as this is the most relevant information for action (calculating only land intersections wouldn't identify which storm events impact the most people). Expected impact is equal to the probability band of the storm event multiplied by the values of the population grid that the band intersects with. So for example, a band in the 10-20% range (red) that intersects with a population of one million would be calculated to have an expected impact of 0.15 * 1,000,000 = 150,000. The total expected impact for a storm event is the sum of these probability * population intersections for each probability band in a given storm event. This is the expected number of people who would be "impacted" in some way by the storm event.

![no-alignment]({{ '/assets/images/projects/automating-typhoon-detection/strike-probability.png' | absolute_url }})
*Strike probability bands. Each band's probability is multiplied by the population underneath it.*

StormSpyder is set up so that the subject line of the email lists the expected impact for the highest-expected impact storm event of the nine-day forecast period. The subject line of the email tells you the expected impact and exactly which countries this storm will affect. It also gives the date at which the impact is expected to be the highest. This way the important information from all the storm types, all the forecast dates, and all the individually forecasted storms can be distilled into a single easily digestible piece of information. Further details are contained in the body of the email, if additional information is needed.

![no-alignment]({{ '/assets/images/projects/automating-typhoon-detection/example-subject.png' | absolute_url }})
*The subject line does most of the work: expected impact, countries and date of the worst storm.*

The body of the emails contains the image taken from the ECMWF website with the highest impact storm, as well as a CSV file that has all the details (storm type, expected impact, impact date, countries affected, forecast date) for every storm event forecast by ECMWF over the next nine days. It's sorted by expected impact, so the storm events with higher expected impact are listed first. StormSpyder is set up to save all the data produced daily into one large CSV file, which may be useful for retrospective analysis.

![no-alignment]({{ '/assets/images/projects/automating-typhoon-detection/example-image.png' | absolute_url }})
*The ECMWF chart for the highest-impact storm, attached to the email.*

![no-alignment]({{ '/assets/images/projects/automating-typhoon-detection/example-report.png' | absolute_url }})
*The attached CSV: every forecast storm event for the next nine days, sorted by expected impact.*

# Lessons

Feels pretty good to see a project through from start to finish in such a short amount of time! And it's a useful reminder that the most valuable recommendation in a report about AI can be one that has nothing to do with AI. The forecasts already existed; what was missing was a way to get the important part of them in front of the right people every morning without anyone having to go and look. Two days of plumbing, plus deploying it so it runs without me, is what bought the extra lead time for the FCDO's Flood Bulletins.
