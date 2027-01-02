---
title: "Benchmarking LLM-Assisted Biosecurity Forecasts"
description: "BioScanCast, an LLM and web scraping tool that forecasts biosecurity risks, tested against about 40 experts with the Biosecurity Forecasting Group."
image: 
  path: /assets/images/projects/benchmarking-biosecurity-forecasts.jpg
  thumbnail: /assets/images/projects/benchmarking-biosecurity-forecasts.jpg
  credit:
    name: Shoonyah
    url: https://www.artstation.com/shoonyah
categories: 
  - Prediction
tags:
  - bioscancast
  - biosecurity
  - forecasting
  - benchmarking
  - pandemic
  - outbreak
  - epidemic
  - surveillance
  - public health
  - llm
  - web scraping
  
last_modified_at: 2026-12-31
---

We built BioScanCast, an LLM-based tool that scans the internet for public health information and forecasts biosecurity risks, and are testing it against approximately 40 human experts in a live forecasting tournament.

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

| **Motivation** | Monitoring public health reports and news for emerging biosecurity risks takes experts hours per week, and no single expert is likely to cover every type of threat |
| **Model** | BioScanCast, a combined LLM and web scraping pipeline that searches, filters and extracts public health information to forecast outbreaks and epidemics |
| **Client** | Biosecurity Forecasting Group |
| **Status** | In Progress |
| **Outcome** | Live trial launched against approximately 40 biosecurity experts on 25 forecast questions, results due once the forecasts resolve at the end of 2026 |

Over the summer of 2025, a large number of our projects at the [Algorithmic Governance Foundation](https://algorithmicgovernance.org/) (AGF) involved combining [large language models (LLMs)](https://en.wikipedia.org/wiki/Large_language_model) with [web scraping](https://en.wikipedia.org/wiki/Web_scraping). One of them [compared vaccine approval policies](https://jess-rapson.com/data/2025/12/31/tracking-asean-vaccine-approval.html) across Southeast Asia. The appeal is that it can collect a large amount of high-quality data that would take human analysts an unrealistically large amount of time to gather.

So, in [August 2025](https://jess-rapson.com/updates/2025-08-31-august/) we proposed taking it one step further. Could the same approach make predictions about [biosecurity](https://en.wikipedia.org/wiki/Biosecurity) risks, and how would those predictions compare to the aggregate predictions of experts? We called the proposed tool BioScanCast, and started applying for a grant to work on it with the [Biosecurity Forecasting Group](https://bioforecasting.substack.com/).

# The Problem

Spotting an outbreak early means keeping an eye on a lot of sources at once: news, academic research and public health reports. Human forecasters may spend hours per week monitoring everything they need to make their predictions.

They're also limited by their own domain. Biosecurity threats vary so widely that it's unlikely any single expert will know about all of them.

![no-alignment]({{ '/assets/images/updates/2025/12-december/domains3.png' | absolute_url }})
*A slide from a [talk I gave in December 2025](https://jess-rapson.com/updates/2025-12-31-december/) on where AI could be most useful. I rated biosecurity as very important and fairly neglected, but not especially tractable.*

If an LLM can do some of this monitoring, surveillance could become much cheaper. But that's a big if, and the only convincing way to find out is to test it against the experts.

# Building BioScanCast

Development [kicked off in March 2026](https://jess-rapson.com/updates/2026-03-31-march/). The pipeline starts with a forecasting question and has five stages. The search stage scans the internet and relevant government websites, and the filtering stage narrows the results down to sources that are reliable and non-redundant. The extraction stage converts those pages to text. The insight stage then pulls out key events and case numbers with their dates, and the forecasting stage uses these to answer the question, with a confidence level attached.

![no-alignment]({{ '/assets/images/updates/2026/04-april/bioscancast.png' | absolute_url }})
*The BioScanCast pipeline, from forecasting question to prediction. Green boxes use an LLM, grey boxes are plain Python.*

We wrote the search and filtering stages [in April](https://jess-rapson.com/updates/2026-04-30-april/), and connected them so the output of one feeds directly into the other. By the time of the trial, the tool also had source-quality checks, custom scraping for dashboards, and the option to look back at its own past insights.

# Testing It Against the Experts

In [June 2026](https://jess-rapson.com/updates/2026-06-30-june/) we officially launched a live trial with the Biosecurity Forecasting Group. Approximately 40 biosecurity experts are competing against our model to forecast the outcomes of 25 actively developing risks, such as measles incidence in North America and [mpox](https://en.wikipedia.org/wiki/Mpox) outbreaks.

![no-alignment]({{ '/assets/images/updates/2026/06-june/outbreak_open.png' | absolute_url }})
*The advertisement for the forecasting round, officially the Outbreak Open.*

There is a third competitor too: a "baseline" model that just uses [Perplexity](https://www.perplexity.ai/) (an AI search engine) to do live research, with none of our custom scaffolding. If BioScanCast can't beat that, all the extra engineering wasn't worth much.

In [August](https://jess-rapson.com/updates/2026-08-31-august/), I worked with [Miranda Smith](https://bioforecasting.substack.com/p/announcing-our-new-co-founders) to finalise the forecast round for comparing the AI and human forecasts.

The forecasts won't resolve until the end of 2026, so there are no results to share yet. The model runs automatically in the meantime, so there's nothing for us to do except wait.

# Why It Matters

The goal is a proof of concept for whether LLMs can help reduce the cost of biosecurity surveillance. The model doesn't need to beat the best expert for that. If it's even just comparable to the median human, that's a strong argument that monitoring public health reports can be partially automated at an extremely low cost. BioScanCast can operate 24/7, and costs only a fraction of a cent to monitor each question.

This is also the question that matters for using algorithms in government more generally: is the tool better, or cheaper for similar quality, than what people would do otherwise? The questions are also about events that hadn't happened yet when the trial launched, so neither side can look up the answer. Whichever way it goes, we'll have learned something about where a tool like this can be trusted.
