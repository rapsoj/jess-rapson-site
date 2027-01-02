---
title: "Tracking ASEAN Vaccine Approval Policies"
description: "Using LexiMine, an LLM-based web scraping tool, to compare vaccine approval policies across ASEAN countries and find gaps in regulation."
image: 
  path: /assets/images/projects/tracking-asean-vaccine-approval.jpg
  thumbnail: /assets/images/projects/tracking-asean-vaccine-approval.jpg
  credit:
    name: ShoonyahPro
    url: https://www.artstation.com/artwork/obYZ94
categories: 
  - Data
tags:
  - asean
  - southeast asia
  - vaccine
  - pharmaceuticals
  - policy
  - jurisdictional scan
  - leximine
  - amr
  - antimicrobial resistance
  - biosecurity
  - llm
  - web scraping
  
last_modified_at: 2026-12-28
---

We adapted LexiMine, our LLM-based web scraping tool, to automatically compare policies across countries and identify gaps in the vaccine approval process in Southeast Asia.

<style>
  .responsive-video {
    position: relative;
    padding-bottom: 56.25%; /* 16:9 aspect ratio */
    height: 0;
    overflow: hidden;
    max-width: 100%;
    background: #000;
  }

  .responsive-video iframe {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    border: 0;
  }

  @media screen and (max-width: 480px) {
    .responsive-video {
      padding-bottom: 75%; /* taller ratio for phones if needed */
    }
  }
</style>

# Project Overview

| **Motivation** | Fragmented regulation across ASEAN countries makes it very difficult for new pharmaceuticals to be approved, and comparing policies country by country is slow work for human analysts |
| **Data** | An LLM-based web scraping tool that classifies whether each country has implemented a given policy, with explanations and sources |
| **Client** | TBD |
| **Status** | Complete |
| **Outcome** | Policy comparison tool deployed on HuggingFace, follow-on interest from the UK's Medicines and Healthcare products Regulatory Agency (MHRA) |

In 2024 I led a student project that built [LexiMine](https://jess-rapson.com/data/2024/05/11/monitoring-amr-llm.html), a tool that combines [web scraping](https://en.wikipedia.org/wiki/Web_scraping) with [large language models (LLMs)](https://en.wikipedia.org/wiki/Large_language_model) to pull structured data out of large amounts of online text. We used it to collect news reports on [antimicrobial resistance](https://en.wikipedia.org/wiki/Antimicrobial_resistance) (microbes evolving to survive the drugs designed to kill them) in India.

By [May 2025](https://jess-rapson.com/updates/2025-05-31-may/) I was looking for a way to build on that and test the tool on a real-world problem. In [July](https://jess-rapson.com/updates/2025-07-31-july/) we got one, through the [Algorithmic Governance Foundation](https://algorithmicgovernance.org/) (AGF): tracking vaccine approval policies in [ASEAN](https://en.wikipedia.org/wiki/ASEAN) (Association of Southeast Asian Nations) countries.

# The Problem

The regulatory landscape for pharmaceuticals in this region is fragmented, which makes it very difficult for new ones to be approved. For antimicrobial drugs, this increases the risk of resistance in countries that are already vulnerable to it.

To find the gaps, you first need to know what each country's policies actually are. This is called a jurisdictional scan: take a list of policies and a list of places, then work out which places have which policies. It's simple to describe and tedious to do, since every combination means searching for, reading and interpreting another set of documents. Human analysts would need an unrealistically large amount of time to do this at scale.

# Adapting LexiMine

The [new version](https://jess-rapson.com/updates/2025-08-31-august/) of the tool takes a list of jurisdictions and a list of policies, and loops through every pair. For each one, it searches the internet and relevant government websites. An LLM then picks out the relevant results, prioritising official and reputable sources. Those pages are scraped or downloaded and converted to plain text, and a second LLM query decides whether the policy is fully implemented, partially implemented or not implemented. It also extracts notes and the source URLs.

![no-alignment]({{ '/assets/images/updates/2025/08-august/leximine.png' | absolute_url }})
*The pipeline for a jurisdictional scan. The LLM only does the green boxes; everything in grey is ordinary Python.*

The LLM is only used for the two steps that need some judgement: deciding what's relevant, and deciding what it means.

# Results

By [September 2025](https://jess-rapson.com/updates/2025-09-30-september/) the team had completed the tool and deployed it on HuggingFace. Although it was built with gaps in the ASEAN vaccine approval process in mind, it can compare any set of policies, at any level of detail, across any set of countries.

![no-alignment]({{ '/assets/images/updates/2025/09-september/deep-resevoir.png' | absolute_url }})
*The finished interface. List some countries, list some policies, and get back a table with a status, an explanation and a source for each pair.*

The tool has fairly substantial limitations (it is not an oracle). I'd put it at [roughly the level of a junior analyst](https://jess-rapson.com/updates/2025-12-31-december/), which is good enough to effectively automate that role for this project.

# Impact

The work quickly led to follow-on interest. As of September 2025, the UK's [Medicines and Healthcare products Regulatory Agency](https://www.gov.uk/government/organisations/medicines-and-healthcare-products-regulatory-agency) (MHRA) was in the process of contracting with us to build on the policy tracker. This is how I hoped the AGF would work: do smaller projects for public-serving groups until the work gets noticed by government bodies.

It also got us thinking about what else LLMs and web scraping could do for biosecurity. The next step was to see whether they could [make predictions](https://jess-rapson.com/prediction/2026/06/30/benchmarking-biosecurity-forecasts.html), and not just collect information.

# Lessons

A lot of the information needed for good policy is already public. It's just scattered across too many websites and documents for anyone to read. Combining LLMs with web scraping is (in my opinion) a relatively unexplored way of getting at it.

"Roughly a junior analyst" is also a useful way to think about how much to trust a tool like this. You wouldn't publish a junior analyst's first draft without checking it, which is why it matters that every answer comes with an explanation and a source.

The comparison has an uncomfortable side, though. I presented this work to a room of undergraduates at the University of Reading in December 2025, and it raised an obvious question: if a tool can do the job of a new graduate pretty decently, what jobs will be left for them when they graduate?
