---
title: "Enhancing Crop Yield Predictions in Rural Bihar with XYieldBoost"
description: "XYieldBoost, an ensemble of XGBoost, CatBoost and LightGBM models that predicts rice and wheat crop yields in Bihar, India, for Digital Green."
image: 
  path: /assets/images/projects/digital-green-agriculture.jpg
  thumbnail: /assets/images/projects/digital-green-agriculture.jpg
  credit:
    name: Shoonyah
    url: https://www.artstation.com/artwork/9EdEoL
categories:
  - Prediction
tags:
  - digital green
  - bihar
  - india
  - crop yield
  - agriculture
last_modified_at: 2026-12-23
---

In collaboration with Digital Green, I led a team to build a machine learning solution that predicts the crop yield per acre of rice or wheat crops in Bihar. The goal is to empower smallholder farmers and break the cycle of poverty and malnutrition in northern India.

# Project Overview

| **Motivation** |  Unpredictable monsoons cause high variability in crop yields, making it very difficult for Bihari farmers to produce consistent income from harvests |
| **Model** | An ensemble predictive machine learning model that predicts and explains seasonal crop yield |
| **Client** | Digital Green |
| **Status** | Complete |
| **Outcome** | Shared results with Digital Green, causal follow-up on fertiliser application, journal article drafted, students building an updated two-year model with Digital Green |

In December 2023 I led a team building a crop yield model for [Digital Green](https://digitalgreen.org/), using survey data they had collected from smallholder farmers in Bihar, in northern India. The model, XYieldBoost, was well received, and it turned into a longer collaboration with Digital Green's Bihar branch through 2024.

# The Problem

Smallholder farmers are crucial contributors to global food production, and in India often suffer most from poverty and malnutrition. These farmers face challenges such as limited access to modern agriculture, unpredictable weather and resource constraints. To tackle this issue, Digital Green collected data via surveys, offering insights into farming practices, environmental conditions and crop yields.

A crop yield model could revolutionise Indian agriculture, and serve as a global model for smallholder farmers. Accurate yield predictions empower smallholder farmers to make informed planting and resource allocation decisions, reducing poverty and malnutrition and improving food security. As climate change intensifies, adaptive farming practices become crucial, making precise yield predictions even more valuable. Solutions developed here can drive sustainable agriculture and ensure a stable food supply for the world's growing population.

# Building XYieldBoost

We used an [ensemble](https://en.wikipedia.org/wiki/Ensemble_learning) method that took the average of three predictions made using tree-based methods, specifically: [XGBoost](https://en.wikipedia.org/wiki/XGBoost), [CatBoost](https://en.wikipedia.org/wiki/CatBoost) and [LightGBM](https://en.wikipedia.org/wiki/LightGBM). All three are great for handling tabular data with non-linear relationships. We also used [cross-validation](https://en.wikipedia.org/wiki/Cross-validation_(statistics)) to train and test our model in order to reduce overfitting.

![no-alignment]({{ '/assets/images/projects/digital-green-agriculture/model.png' | absolute_url }})
*The XYieldBoost pipeline: lots of cleaning and feature engineering, three boosted tree models, and an average at the end.*

However, I think the most important part was the data cleaning stage. We probably spent 95&#37; of the time on data cleaning, which involved working to understand the variables and reading literature on which variables affect crop yield in Bihar/India. As a result, we learned about different agricultural traditions in North Bihar vs. South Bihar (which is more agriculturally productive and employs the Ahar Pyne agricultural system, leveraging channels and retention ponds to manage water resources and adapt to Bihar's unpredictable weather). We also learned about the importance of the monsoon in Bihar agricultural cycles. Kharif crops, such as rice, are sown during the monsoon season from June to September and are watered by monsoon rainfall. These crops do well with high rain in winter. Rabi crops, such as wheat, are sown in mid-November – preferably after the monsoon rains are over – and are watered by percolated rainfall. These crops are spoiled by high rain in winter. We also learned about nitrogen cycles, fertiliser application methods and irrigation techniques.

With all of this information, we had a pretty good idea that the region in which the crops were grown was important (North vs. South Bihar), as were the various dates on which key agricultural steps were taken, as were the fertilisation choices. We engineered our data to reflect this, and selected the top variables using recursive feature elimination with cross-validation.

# Results

We also took additional steps to ensure that the end user of the data (Digital Green) would be able to make as much use as possible of our results. To provide them with additional insights, we calculated [Shapley values](https://en.wikipedia.org/wiki/Shapley_value) for each variable, which are the average expected marginal contribution of one variable after all possible combinations have been considered. These can be seen similarly to the variable importance indicators that can be extracted from random forest models.

![no-alignment]({{ '/assets/images/projects/digital-green-agriculture/shapley.png' | absolute_url }})
*Shapley values for the model's top variables: how much each one pushes predicted yield up or down.*

Digital Green may be able to leverage the information provided by the Shapley values to improve crop yield for Bihar farmers. For example, as seen in the above plot, applying organic fertiliser directly to the soil in the previous crop cycle was very consistently associated with higher yield per acre. It might then be worthwhile for Digital Green to spread this information to farmers, or possibly even invest in directly giving them fertilisation tools that enable direct soil application.

![no-alignment]({{ '/assets/images/projects/digital-green-agriculture/shapley_single.png' | absolute_url }})
*The same idea for a single prediction: which variables moved one farm's predicted yield away from the average.*

All the code and data for this analysis can be found [here](https://github.com/rapsoj/crop-yield-estimate/tree/main/final-submission).

# Impact

A correlation in a yield model isn't a recommendation you can give to farmers, so in 2024 I went back to that fertiliser finding. Our model had detected a pretty strong relationship between root-based (as opposed to broadcasting) organic fertiliser application and higher crop yields. [In May 2024](https://jess-rapson.com/updates/2024-05-31-may/) I did some quasi-experimental analysis ([propensity score matching](https://en.wikipedia.org/wiki/Propensity_score_matching)) to confirm this relationship had a causal basis, using 2022 data supplied by Digital Green. My team then worked with Digital Green and the [Bihar Rural Livelihoods Promotion Society](https://brlps.in/) to verify the relationship on 2023 data, with the hope of enabling these organisations to give recommendations to subsistence farmers that can increase their crop yields.

[In June](https://jess-rapson.com/updates/2024-06-29-june/) I completed a literature review on fertiliser application methods and propensity score matching, and [in July](https://jess-rapson.com/updates/2024-07-31-july/) I wrote most of the skeleton of an article to be submitted to [*Artificial Intelligence in Agriculture*](https://www.sciencedirect.com/journal/artificial-intelligence-in-agriculture). It got set aside for the more time-sensitive [White Nile flood project](https://jess-rapson.com/prediction/2024/08/28/inflow-white-nile.html) (one of those projects with progress, but not results, that suffered from my splitting my focus in too many ways).

More usefully, two students started working with Digital Green to build an updated model for 2024. It uses two years of data instead of the single year Digital Green could provide for our original model, and works to avoid some of the overfitting issues guaranteed to be present in the original.

# Lessons

The most important part of this project wasn't the model; it was the 95&#37; of time spent understanding the data. Knowing about monsoon cycles, kharif and rabi crops, and how farmers in North and South Bihar actually work is what told us which features to build. A domain-neutral pass at the same spreadsheet would have missed most of it.

The second lesson is about what counts as impact. A model that explains yields is interesting; a tested, causal recommendation that Digital Green and the state livelihoods programme can pass on to farmers is useful. As I put it at the time, an updated model in Digital Green's hands "will be more impactful than any academic paper."
