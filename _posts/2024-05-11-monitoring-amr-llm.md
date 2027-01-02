---
title: "Monitoring Antimicrobial Resistance Using Large Language Models"
description: "LexiMine, a tool that uses web scraping and large language models (LLMs) to track antimicrobial resistance (AMR) in Indian local news."
image: 
  path: /assets/images/projects/monitoring-amr-llm.jpg
  thumbnail: /assets/images/projects/monitoring-amr-llm.jpg
  credit:
    name: IGNATIOU
    url: https://www.artstation.com/artwork/XgQxry
categories:
  - Data
tags:
  - amr
  - antimicrobial resistance
  - health
  - llm
  - large language model
  - web scraping
  
last_modified_at: 2026-12-21
---

I led a team that used Selenium to scrape the internet for AMR-related stories from regions of interest, then applied public large language models to extract relevant information from the articles (type of threat, location, number of people affected, antibiotics administered etc.) for storage in a global AMR surveillance spreadsheet.

# Project Overview

| **Motivation** | Local news has the potential to aid in detection of antimicrobial resistance (AMR) risks, however, articles may be in local languages or be too numerous for humans to read in full |
| **Data** | Produced a database on AMR-related reports from Indian news and developed an open source LLM-based web crawler |
| **Client** | Public health researchers and policymakers |
| **Status** | Complete |
| **Outcome** | TBD |

Back in spring 2024, I was working part-time as a lead researcher at the [Future Impact Group](https://futureimpact.group/), running [four six-week student projects at once](https://jess-rapson.com/updates/2024-05-31-may/). All of them revolved around producing high-quality "missing" datasets, i.e. datasets that could be very useful for policy but simply don't exist yet. This was one of them.

The question was whether you could use the internet, and specifically local news, as an early warning system for [antimicrobial resistance (AMR)](https://en.wikipedia.org/wiki/Antimicrobial_resistance) (bacteria and other microbes evolving to survive the drugs designed to kill them). What started as a student dataset project ended up having a surprisingly long afterlife.

# The Problem

Local news has a lot of potential for detecting AMR risks. The catch is that these articles are often written in local languages, and there are far too many of them for humans to read in full. No public health team has the analysts to sit and read every regional newspaper on the off chance that one of them mentions a drug-resistant infection.

So the information exists, but in a form that is essentially unusable at scale. That is exactly the kind of gap where an algorithm can do something humans can't: read everything, all the time, and pull out only the parts that matter.

# Building the Tool

The approach had two halves. First, we used [Selenium](https://en.wikipedia.org/wiki/Selenium_(software)) (a tool for automating a web browser, commonly used for scraping) to crawl the internet for AMR-related stories from our regions of interest. Second, we passed the articles to public [large language models (LLMs)](https://en.wikipedia.org/wiki/Large_language_model) to extract the relevant information from each one: the type of threat, the location, the number of people affected, the antibiotics administered, and so on. Everything extracted was stored in a structured AMR surveillance spreadsheet.

We focused on Indian news, and the result was two things: a database of AMR-related reports from Indian news sources, and an open-source, LLM-based web crawler that could be pointed at other topics. The crawler is called [LexiMine](https://github.com/rapsoj/monitoring-amr/tree/main/tool) (my untested hypothesis is that giving a model a cute name increases its probability of being used).

Running the team was as much of a learning experience as the technical side. A few things that worked: setting aside meeting time for roundtable discussions, where every student presents their work and raises the problems they've hit for the group to discuss, rather than using meetings just to assign tasks. Also, making [Gantt charts](https://en.wikipedia.org/wiki/Gantt_chart) before the project kicks off is a lifesaver.

# A Second Life: Comparing Policies Across Jurisdictions

After the student project wrapped up, LexiMine mostly sat on GitHub. By [May 2025](https://jess-rapson.com/updates/2025-05-31-may/) I was actively looking for a way to take it further, including attending a lecture at the Martin School on what turns spillovers into pandemics in search of academics who might be interested in the tool. I really wanted to run a project that built on what we had done, to actually test the tool in a real-world setting.

That chance came in [July 2025](https://jess-rapson.com/updates/2025-07-31-july/), when we picked up a project through the [Algorithmic Governance Foundation](https://algorithmicgovernance.org/) to use LexiMine for a real biosecurity problem: tracking approval policies for vaccines and antimicrobial pharmaceuticals in [ASEAN countries](https://en.wikipedia.org/wiki/ASEAN). The fragmented regulatory landscape in this region makes it very difficult for new pharmaceuticals to be approved, which increases the risk of antimicrobial resistance in already vulnerable countries.

This meant turning the tool from a news monitor into something that performs **jurisdictional scans**, i.e. comparing policies across different regions. The [restructured pipeline](https://jess-rapson.com/updates/2025-08-31-august/) takes a list of jurisdictions and a list of policies and loops through every pair. For each one, it searches the internet and relevant government websites, uses an LLM to filter the results down to relevant (and preferably official and reputable) sources, scrapes and converts those pages to text, and then has an LLM classify the policy as fully implemented, partially implemented or not implemented, along with notes and source URLs. The output is a CSV of policy statuses.

![no-alignment]({{ '/assets/images/updates/2025/08-august/leximine.png' | absolute_url }})
*The LexiMine pipeline, restructured for jurisdictional scans. Grey boxes are plain Python; green boxes are where the LLM comes in.*

By [September 2025](https://jess-rapson.com/updates/2025-09-30-september/), the AMR tracking team had completed and deployed the tool on HuggingFace. It can instantly compare any set of policies, at any level of detail, across any set of jurisdictions, with a specific application in identifying gaps in the vaccine approval process across ASEAN countries.

![no-alignment]({{ '/assets/images/updates/2025/09-september/deep-resevoir.png' | absolute_url }})
*The deployed interface: pick your models, list some countries and policies, and press the button.*

# What Came Next

The bigger legacy of this project is what it led to. Having seen how far LLMs and web scraping could go for biosecurity, we wanted to [take it one step further](https://jess-rapson.com/updates/2025-08-31-august/): not just collecting information, but using it to make predictions, and checking those predictions against aggregate expert forecasts.

That became [BioScanCast](https://jess-rapson.com/updates/2026-04-30-april/), a combined LLM/web scraper that tracks and forecasts epidemiological risks. In [June 2026](https://jess-rapson.com/updates/2026-06-30-june/), the AGF launched a live trial in partnership with the [Biosecurity Forecasting Group](https://bioforecasting.substack.com/), with approximately 40 biosecurity experts competing against the model to forecast 25 actively developing biosecurity risks (such as measles incidence in North America and mpox outbreaks). The forecasts resolve at the end of 2026.

# Lessons

The first lesson is about data. Combining LLMs with web scraping is (in my opinion) a relatively unexplored way to get a large amount of high-quality data that would otherwise take human analysts an unrealistically large amount of time to collect. A lot of the evidence that governments need already exists somewhere on the internet. It just isn't in a form anyone can use, and turning it into a structured dataset is exactly the kind of tedious work algorithms are good at.

The second is about use. The 2024 version of this tool was a neat dataset and an open-source crawler, but it took more than a year, and a client with a concrete question, for it to be tested on a real problem. Tools don't find their users on their own. The jurisdictional-scan version was useful precisely because it answered a question someone actually had (where are the gaps in pharmaceutical approval across ASEAN?) in the format they needed (a table of policy statuses with sources attached).

That second version also points to a broader use for algorithms in government. Comparing what different governments actually do, across dozens of jurisdictions and policies, is slow and expensive research that usually only well-resourced institutions can afford. A tool that does a first pass automatically, with its sources attached so a human can check every claim, makes that kind of evidence available to much smaller teams, and makes it far easier to spot where the gaps are.
