---
title: "Improving Flood Prediction Along the White Nile with Neural Networks"
description: "INFLOW-AI, a transformer and ConvLSTM model that forecasts extreme White Nile flooding in South Sudan, informing UNHCR, MSF and Red Cross decisions."
image: 
  path: /assets/images/projects/inflow-white-nile.jpg
  thumbnail: /assets/images/projects/inflow-white-nile.jpg
  credit:
    name: Blake Butler
    url: https://www.artstation.com/artwork/1nBPA2
categories: 
  - Prediction
tags:
  - neural network
  - early action
  - anticipatory action
  - flooding
  - south sudan
  - white nile
  - nile
  - spatio-temporal
  - forecasting
  
last_modified_at: 2026-12-28
---

I built a two-stage neural network to automatically predict extreme out-of-sample inundation extent in the White Nile basin in South Sudan using satellite data from open sources.

# Project Overview

| **Motivation** | Flooding in the White Nile basin in South Sudan is difficult to predict due to the risk of future flood events exceeding past records, impairing the timely and effective distribution of humanitarian aid |
| **Model** | A two-stage neural network (a temporal transformer and a spatial ConvLSTM) producing temporal and spatial predictions of inundation in South Sudan |
| **Client** | University of Reading |
| **Status** | Complete |
| **Outcome** | Produced live predictions of flooding from the 2024 flood season, deployed both models on JASMIN, informed UNHCR and MSF decision-making and an IFRC Early Action Protocol that releases funding to the South Sudan Red Cross, and published the methodology paper |

In [June 2024](https://jess-rapson.com/updates/2024-06-29-june/), I was invited to an emergency flood forecasting workshop at the University of Reading, where a group of climate scientists (and me) brainstormed new ways to better forecast flooding in the White Nile river basin in South Sudan. I came out of it with a new project, and within a few weeks had a preliminary model: a [ConvLSTM](https://arxiv.org/abs/1506.04214) (convolutional long short-term memory) network that uses the spatio-temporal structure of past flood inundation data. Basically, the model looks at the historical flood patterns and predicts where the water will go next.

![GIF Title](https://media.giphy.com/media/STWeGOKvTysVq4GatY/giphy.gif)
*It's very beautiful to watch the flow patterns of the Nile, breathing and pulsing as if it were a living organism.*

![no-alignment]({{ '/assets/images/updates/2024/06-june/prelim-results.png' | absolute_url }})
*Preliminary results from the first ConvLSTM model, tentatively called NileNet. It later grew up into INFLOW-AI.*

That preliminary model turned into almost a full year as my primary project, and one of the most impactful projects I've worked on so far.

# The Problem

The floods in South Sudan are of particular concern due to the extreme vulnerability of the populations living alongside the river and the extreme flood extents produced by the White Nile. Large portions of the country, including the Bentiu refugee camp, have experienced flooding for several years, ever since unprecedented flooding in 2021 engulfed the camp and surrounding areas and never fully receded. Being able to predict the patterns of these floods has the potential to improve major decisions on settlements, aid distribution, and evacuation procedures.

![no-alignment]({{ '/assets/images/updates/2024/07-july/nile-flooding.png' | absolute_url }})
*In 2024, the Sudd basin was flooded much more than normal in a way that no model was able to predict. The challenge was to build a model that can predict these kinds of extreme events without any equivalent samples in the training data.*

The primary challenge of the data is that the issue being modelled (extreme flooding events) may not have occurred yet. While the Sudd basin has been inundated beyond normal levels for several years, the 2024 flood situation was unprecedented and was not predicted by any existing models. According to the [TAMSAT](https://www.tamsat.org.uk/) rainfall data, 2024 had the highest cumulative rainfall anomaly of any year on record. So the question at hand was: if a similarly unprecedented situation were to occur several years from now, could the model predict it?

![no-alignment]({{ '/assets/images/updates/2024/09-september/rainfall.png' | absolute_url }})
*According to the TAMSAT data, 2024 had the highest cumulative rainfall anomaly of any year on record.*

![no-alignment]({{ '/assets/images/updates/2024/07-july/percent-inundated.png' | absolute_url }})
*The prediction challenge is that while some areas of the basin are always inundated, there are a very small portion of crucial areas (mainly refugee camps and other human settlements) that are flooded, but only very rarely.*

![no-alignment]({{ '/assets/images/updates/2024/07-july/rare-inundation.png' | absolute_url }})
*A model that can predict when these areas will be inundated would be instrumental in allocating aid. In addition, aid agencies are interested in knowing when/why the current high levels of flooding will dissipate.*

Given the potential stakes (possibly affecting aid allocations, relocation recommendations, and budgeting), I wanted to be absolutely certain that the model performed as well as possible.

# Building the Model

The first few months were not glamorous. [Most of the early work](https://jess-rapson.com/updates/2024-07-31-july/) went into irritating raster transformations, spatial compression, and parallelisation just to make the data usable and the model runnable. There weren't many fun graphs to show for a while.

Once that was out of the way, the real problem was getting the model to perform well on out-of-sample extreme values (which I later started calling OSEV). This is definitely easier said than done, as neural networks fundamentally struggle with extrapolating beyond values present in the training set (though they fit exceptionally well to data that resembles the training sample, hence their appeal).

The project involved testing a large number of potential solutions and further developing the best-performing method. These included:

1. Hierarchical models, where one model is trained on non-extreme data, one on extremely low data (drought), and one on extremely high data (flood); an additional model is used to determine which model should be used to issue the prediction, as proposed by Li, Xu, and Anastasiu (2023) in *An Extreme-Adaptive Time Series Prediction Model Based on Probability-Enhanced LSTM Neural Networks*

2. Quantile neural networks, where [pinball loss](https://en.wikipedia.org/wiki/Quantile_regression) is used during training to natively produce estimates of different quantiles, providing a better understanding of uncertainty

3. Linear-based gradient constraints, where the gradient descent process is restricted such that the neural network forms near-linear associations between variables (this helps with overfitting, but may render the complexity-modelling benefits of neural networks moot)

4. Extreme value loss, where the loss function is set to punish inaccuracies on extreme values substantially more than equivalent inaccuracies on average values

5. Multi-model ensembles, where the outputs of neural networks are combined with other models like tree-based methods or quantile regression, which may be more capable of extracting relationships beyond those present in the training data

Testing extreme values was done by excluding the 2024 flooding situation completely from the training data and testing to see which models were best at predicting it.

One of the core improvements turned out to be a very simple one, borrowed from basic time series methods: [seasonally differencing](https://otexts.com/fpp3/stationarity.html) the target. Instead of predicting the raw flood extent, the model predicts the change relative to the usual seasonal pattern. This forces the out-of-sample extreme distribution to look much more like the typical case the model was trained on, and the benefit is even bigger when predicting recursively (by summing the predicted changes).

![no-alignment]({{ '/assets/images/updates/2025/05-may/rc3-1.png' | absolute_url }})
*Seasonally differencing the targets: one of the core improvements for predicting out-of-sample extremes.*

![no-alignment]({{ '/assets/images/updates/2025/10-october/dphil1.png' | absolute_url }})
*Example of out-of-sample extreme values (OSEV) for White Nile inundation extent in South Sudan.*

![no-alignment]({{ '/assets/images/updates/2025/10-october/dphil3.png' | absolute_url }})
*Before differencing, the test data (orange) looks nothing like the training data (blue) and contains 35 values more than five standard deviations outside it. After differencing, it contains none.*

The model I originally deployed, INFLOW-AI, works in two stages (I've since changed some of the details, more on that below). First, a temporal model: a [transformer](https://en.wikipedia.org/wiki/Transformer_(deep_learning)) predicts the percentage of the total area that will be flooded in each dekad (a roughly ten-day period). Uncertainty comes from [Monte Carlo dropout](https://arxiv.org/abs/1506.02142), which gives a best case, a likely case and a worst case.

Second, a spatial model: a ConvLSTM trained on spatio-temporal data for the region, split into overlapping patches. Its inputs are the first principal component of highly correlated [HydroBASINS](https://www.hydrosheds.org/products/hydrobasins) data, elevation, inundation patterns, rainfall, and soil moisture. It predicts the probability of each pixel being flooded, then the patches are stitched together and filled in order of descending probability until the percentage predicted by the temporal model is reached.

The spatial model was the harder of the two to evaluate. Unlike the temporal model, there was no existing baseline model to compare it to, so for [a long time](https://jess-rapson.com/updates/2024-09-30-september/) the only comparisons available were default baselines like the persistence model (predict the same flooding as the previous dekad) and the constant-fill model (predict the same area of flooding as the temporal model, filling in the regions that are historically more likely to be flooded first). Both of these are quite bad, and thus quite easy to beat, which can misleadingly make a model look better than it actually is. I avoided showing the spatial results too much in meetings until I could assess them more honestly.

![no-alignment]({{ '/assets/images/updates/2024/09-september/model-metrics.png' | absolute_url }})
*Early spatial results beat the baselines, but since the baselines were bad to begin with, that alone said little about how useful the model would be.*

# Results

The real test came during the 2024 flood season itself. By [November 2024](https://jess-rapson.com/updates/2024-11-30-november/), I could look back at the predictions I had made for September and October and compare them with what the satellites actually observed.

![no-alignment]({{ '/assets/images/updates/2024/11-november/predictions.jpg' | absolute_url }})
*Predicted flood coverage (red, with 95% confidence interval) against MODIS satellite observations (blue) for the 2024 flood season. Highly accurate, and in a record-breaking year.*

On the full evaluation, the seasonally differenced transformer was the best temporal model on the test set and had the lowest squared error on the extreme values (while the same transformer without differencing was the worst by a long way). The two-stage ConvLSTM spatial model beat both the historic average and persistence baselines, most clearly on precision.

![no-alignment]({{ '/assets/images/updates/2025/10-october/dphil4.png' | absolute_url }})
*Results for both stages: the seasonally differenced transformer beats the alternatives, and the two-stage ConvLSTM beats the baselines.*

![no-alignment]({{ '/assets/images/updates/2025/07-july/metrics.png' | absolute_url }})
*Classification metrics for the INFLOW-AI local spatial interpolation models and the ConvLSTM model predictions. The best score for each metric is bolded.*

![no-alignment]({{ '/assets/images/updates/2025/07-july/radar.png' | absolute_url }})
*The same comparison against the historic average and the persistence model. (Technically the same thing as the chart above with less information, but aren't radar charts fun?)*

All in all, the model thoroughly beats all the available baselines, which hopefully justifies its cost in terms of my grant and time. The full methodology and evaluation are in the [paper](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-66/egusphere-2026-66.pdf).

# Impact

In [January 2025](https://jess-rapson.com/updates/2025-01-31-january/), I fully deployed the model ([available on GitHub](https://github.com/rapsoj/INFLOW-AI)), to be run through [JASMIN](https://jasmin.ac.uk/about/) so that the predictions are live and accessible to the humanitarian agencies using them to make funding and deployment decisions. By [April](https://jess-rapson.com/updates/2025-04-30-april/), I attended a UNHCR presentation where the model was referenced, with no need for me to present at all, because the entire process was automated.

![no-alignment]({{ '/assets/images/updates/2025/04-april/un-presentation.jpg' | absolute_url }})
*Pleased to see the model having a direct impact on decision-making.*

One last major addition before I let the model go: a [trigger mechanism](https://jess-rapson.com/updates/2025-05-31-may/) that alerts humanitarian agencies when the forecasted flood is predicted to exceed a given threshold change from that year's dry season. The model is now linked to the IFRC's [Early Action Protocol for floods in South Sudan](https://reliefweb.int/report/south-sudan/south-sudan-floods-early-action-protocol-operation-no-mdrss017): a pre-agreed plan for which actions to take when a forecast crosses a threshold. In practice, this means [humanitarian funding](https://go-api.ifrc.org/api/downloadfile/93644/MDRSS017sEAP) is released to the South Sudan Red Cross when the predicted flood extent crosses a threshold of severity relative to the current year's dry season baseline.

![no-alignment]({{ '/assets/images/updates/2025/05-may/rc3-3.png' | absolute_url }})
*The trigger mechanism, which alerts humanitarian agencies when the forecast flood exceeds a set change from the dry season.*

In [July 2025](https://jess-rapson.com/updates/2025-07-31-july/), I put the final touches on the spatial model and deployed it to JASMIN as well. Our collaborators at [Médecins Sans Frontières (MSF)](https://www.msf.org/) were very keen to get it, as it can inform decisions at a highly granular level (whereas the temporal model is more useful for high-level funding decisions and advocacy). They worked directly with me on the maps the model automatically produces roughly every ten days, to find the version that is most useful to people on the ground.

![no-alignment]({{ '/assets/images/updates/2025/07-july/ssd.png' | absolute_url }})
*All three forecast scenarios on a single map. The worst case uses the top 95th percentile of the temporal prediction to set how many pixels the spatial model fills, the best case uses the bottom 95th percentile, and the likely case uses the median.*

![no-alignment]({{ '/assets/images/updates/2025/07-july/unity.png' | absolute_url }})
*Zooming in on Unity State and the MSF projects located there.*

Along the way, I presented the work at the Red Cross "Long Night of Research" (a 24-hour presentation marathon, where my 7.00 AM slot suited neither American nor European audiences, though one Red Cross employee emailed afterwards to say thanks), went back to Reading to present it to one of the project funders, and wrote up the methodology paper for *[Geoscientific Model Development](https://www.geoscientific-model-development.net/)*. In [January 2026](https://jess-rapson.com/updates/2026-01-31-january/), I presented it at the INFLOW workshop in Nairobi (twice), then for two straight hours (!!) to engineers at [ICPAC](https://www.icpac.net/) (the IGAD Climate Prediction & Applications Centre).

<img src="{{ '/assets/images/updates/2026/01-january/jessica-rapson-icpac-nairobi.jpg' | absolute_url }}" alt="Jessica Rapson presenting the INFLOW-AI flood forecasting model to engineers at ICPAC in Nairobi" loading="lazy" decoding="async">
*Presenting INFLOW-AI to engineers at ICPAC in Nairobi.*

In [July 2026](https://jess-rapson.com/updates/2026-07-31-july/), I was invited to present at the [International Telecommunication Union](https://en.wikipedia.org/wiki/International_Telecommunication_Union)'s AI for Good Global Summit in Geneva, on a panel about AI for early warnings. INFLOW-AI was one of the few models being showcased that was actually deployed in the field.

<img src="{{ '/assets/images/updates/2026/07-july/jessica-rapson-ai-for-good-global-summit-panel-geneva.png' | absolute_url }}" alt="Jessica Rapson on a panel about AI for disaster resilience at the ITU AI for Good Global Summit in Geneva" loading="lazy" decoding="async">
*My panel at the AI for Good Global Summit.*

The model itself has also kept changing. The deployed flood extent forecasting model is now non-[autoregressive](https://en.wikipedia.org/wiki/Autoregressive_model): it no longer uses past flood extent itself to predict future extent, since it was overfitting on that variable instead of learning from the physical drivers of flooding. It also no longer uses [principal component analysis (PCA)](https://en.wikipedia.org/wiki/Principal_component_analysis), and it constantly retrains and re-evaluates its performance as new data comes in, so the model weights always stay up to date with the newest data.

The problem of out-of-sample extreme values also became the starting point for my [DPhil research](https://jess-rapson.com/updates/2025-10-31-october/), which looks at improving how high-variance machine learning models predict extremes more generally (for floods, cyclones, wildfires, etc.).

# Lessons

The first lesson is about what happens after deployment. I truly started to understand the meaning of [hidden technical debt](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) in machine learning on this project. I was constantly messaged to fix the model, comment on its results, and fix faulty input data sources whose methods had changed since I built it. There seems to be no clear, easy way to deploy a live model out into the world without ongoing maintenance costs, and anyone building algorithms for public decision-making needs to plan (and budget) for that from the start.

The second is how difficult it is to connect analysis with impact. The same model produces outputs for very different people: total flood extent for high-level funding decisions and advocacy, and granular maps for MSF teams on the ground. The maps only became useful by iterating on them directly with MSF, not by me guessing what they needed from the outside.

The third, and the one I've carried forward most, is that a forecast only changes anything when it is tied to an action. The Early Action Protocol linked to this model sets out in advance what the IFRC will do when the forecast crosses a threshold, so the prediction doesn't just end up as a line in a report to a minister who calls a meeting to understand what it says. That idea is now the basis of the [Model-Action Protocols](https://jess-rapson.com/updates/2026-06-30-june/) I use for every [Algorithmic Governance Foundation](https://algorithmicgovernance.org/) project: documents agreed with the partner organisation that explicitly link model outputs to approved actions, and that name a specific person to manage the model after handover. Linking models to actions is, I think, by far the biggest implementation gap in algorithmic governance.

That gap was evident at the [Geneva summit](https://jess-rapson.com/updates/2026-07-31-july/) too. Much of the work that went into making INFLOW-AI operational had relatively little to do with AI itself, and more to do with working out how the model could fit into existing humanitarian funding arrangements. We can get increasingly good at predicting a disaster without getting any better at responding to it.
