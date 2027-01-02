---
title: "Increasing the Efficacy of the G7 and G20 Using Predictive AI"
description: "A machine learning tool that predicts which G7 and G20 summit commitments each member will meet, built for the G7 and G20 Research Groups."
image: 
  path: /assets/images/projects/g7-g20-commitments.jpg
  thumbnail: /assets/images/projects/g7-g20-commitments.jpg
  credit:
    name: Katrina S. Fedukowski
    url: https://www.artstation.com/artwork/r93ox5
categories:
  - Prediction
tags:
  - development
  - economy
  - international cooperation
  - g7
  - g20
  - international governance
  - international
  - canada
  - united states
  - france
  - european union
  - eu
  - united kingdom
  - uk
  - us
  - usa
  - germany
  - italy
  - japan
last_modified_at: 2026-12-23
---

Data collected by the G7 and G20 Research Groups has made it possible to produce data-driven estimates of the probability that each member nation will meet their summit commitments. I developed this predictive model to enable Sherpas to better allocate resources towards at-risk commitments, thus making the G7 and G20 more effective.

# Project Overview

| **Motivation** |  Fewer than two thirds of commitments made by leaders at past G7 and G20 summits have been met in full |
| **Model** | An interactive machine learning-based tool that predicts the probability that each member nation will meet a given summit commitment |
| **Client** | G7 and G20 Research Groups |
| **Status** | Complete |
| **Outcome** | Shared results with G20 Sherpas, presented work at the G20 Delhi Summit, extended with an electoral-cycle predictor at the 2024 G7 Puglia Summit |

I have worked as a Senior Researcher with the [G7 Research Group](https://www.g7.utoronto.ca/about/index.html) for several years. Alongside commentary on what G7 leaders propose on AI, [my role](https://jess-rapson.com/updates/2024-06-29-june/) is to build a machine learning model that predicts which commitments G7 leaders are most likely to follow through with after each Summit. This post is about that model.

# The Problem

During its almost 50-year existence, [the G7 has served as an international forum](https://en.wikipedia.org/wiki/G7) for promoting the liberal and democratic ideals championed by its members. To this effect, the organisation has collectively made over six thousand commitments to tackle issues such as global development, climate change, health policy and financial regulation. Historically, however, only 62&#37; of these commitments have been met in full. For the G7 to succeed in its mission, it is critically important that member nations comply with the commitments that they themselves make.

# The Tool

[Past research](https://www.globalgovernanceproject.org/increasing-the-impact-of-the-g7-2/) has shown that the underlying factors behind whether G7 member nations will comply with commitments primarily relate to immutable properties such as the economic position of the country or past compliance with similar commitments. These factors cannot be leveraged to improve the probability of compliance as they cannot be changed. However, by building a model to predict compliance, it becomes possible to identify which member nations are the least likely to meet their G7 commitments – enabling resources to be leveraged to assist the member nation in fulfilling their obligations. This could improve the overall efficacy of the G7. 

![no-alignment]({{ '/assets/images/projects/g7-g20-commitments/tool1.png' | absolute_url }})
*The G7 Compliance Simulator.*

The [G7 Compliance Simulator](https://g7-utoronto.shinyapps.io/compliance-tool/) seeks to do exactly this. Interested parties can access the tool online and enter relevant information to identify which member nations may need assistance in meeting their G7 obligations.

![no-alignment]({{ '/assets/images/projects/g7-g20-commitments/tool2.png' | absolute_url }})
*Enter the details of a commitment, and get the probability that each member will meet it.*

# How It Works

Using each G7 members’ historic performance on 655 individual commitments (a total of 5,994 individual assessments) the impact of various summit and commitment characteristics were fitted to a binomial regression model.

This revealed that several key characteristics of summits and commitments, such as references to democracy or human rights, holding ministerial meetings before G7 summits, forming official G7 bodies in the relevant issue-area, and hosting the summit were associated with a significant increase in the probability of a given member nation complying with a specific G7 commitment.

![no-alignment]({{ '/assets/images/projects/g7-g20-commitments/summit.png' | absolute_url }})
*Summit and commitment characteristics associated with higher (or lower) compliance.*

Similarly, the summit host country appeared to influence levels of compliance. Compliance levels were higher when the United Kingdom hosted the G7 summit and lower when France and Canada hosted.

![no-alignment]({{ '/assets/images/projects/g7-g20-commitments/host.png' | absolute_url }})
*Compliance by summit host.*

There was also variation in the probability of compliance between G7 members. The European Union and United Kingdom were more likely to fulfil commitments, while France, Japan, and Italy were less likely to do so.

![no-alignment]({{ '/assets/images/projects/g7-g20-commitments/member.png' | absolute_url }})
*Compliance by G7 member.*

Finally, compliance probability varied by the commitment’s area of focus. Compliance was more likely for commitments regarding social policy, international cooperation, information and communications technology (ICT) and digitisation, labour and employment, and energy. Compliance was less likely for commitments regarding education and gender.

![no-alignment]({{ '/assets/images/projects/g7-g20-commitments/issue.png' | absolute_url }})
*Compliance by issue area. Education and gender bring up the rear.*

# Results and Caveats

Despite the many significant variables that were found, the overall explanatory power of the model is very low. Even when all summit characteristics, member nation properties, and commitment features are considered together, only 7.3&#37; of the variance in G7 compliance could be explained (McFadden’s pseudo R2). This suggests that the majority of G7 compliance may be determined by unknown factors or may be simply random.

Nonetheless, there is hope for increasing G7 effectiveness. All the significant variables examined can be combined into a model to predict future compliance. The binomial logistic regression model can predict compliance in a holdout set with 67&#37; accuracy, while a random forest classifier model trained on the same data is able to predict compliance with 70&#37; accuracy. Though not perfect, this second model performs much better than chance, enabling potential compliance issues to be detected with the simulation tool as soon as commitments are made so that resources can be directed accordingly. 

Increasing G7 effectiveness by leveraging patterns associated with higher probabilities of compliance is extremely difficult, as most performance is likely determined by factors outside the control of the organisation. However, by using available data to predict future compliance, it may be possible to direct resources to assist member nations at higher risk of failing to meet their obligations — thus improving the overall ability of the G7 to achieve its goals.

In 2024 I went back to the model at the [G7 Summit in Puglia](https://jess-rapson.com/updates/2024-06-29-june/), where I spent my time adding electoral cycles as a predictor, given the upcoming legislative election in France. From this, we were able to find that changes of power in legislative or executive branches are associated with a lower probability of meeting G7 commitments.

<img src="{{ '/assets/images/updates/2024/06-june/jessica-rapson-g7-puglia-summit.jpg' | absolute_url }}" alt="Jessica Rapson attending the 2024 G7 Summit in Puglia, Italy" loading="lazy" decoding="async">
*The symbol for G7 Puglia was an olive tree with seven branches representing each of the G7 members.*

# Impact

The results were shared with the G20 Sherpas (the leaders' personal representatives who negotiate the commitments), and I presented the work at the 2023 G20 Summit in New Delhi. The electoral-cycle extension followed at Puglia in 2024. The simulator is online for anyone interested in which members may need help meeting their obligations.

# Lessons

The model's most honest result is its low explanatory power: only 7.3&#37; of the variance in compliance is explained by everything we could measure about summits, members and commitments. Watching the G7 up close since has made me think that's not a modelling failure. G7 and G20 commitments are not binding in any way, so they really only work if the leaders are willing to cooperate. As I [wrote in 2025](https://jess-rapson.com/updates/2025-02-28-february/), the forces that move governments to act on an international scale are almost entirely domestic political ones, which fits the electoral-cycle finding: when power changes hands at home, commitments made abroad tend to slip.

It also limits what a compliance model can do. Predicting which commitments are at risk only helps if there are specific commitments to predict and a forum willing to act on the predictions. The 2025 Kananaskis Summit produced [no communiqué with specific commitments](https://jess-rapson.com/updates/2026-06-30-june/) at all, just six joint statements of vague shared values, and I've since stopped attending the Summits until they can once again be a productive forum. An algorithm can tell you where the weak points of an accountability system are; it can't supply the accountability.

*All data and code for this analysis can be found [here](https://github.com/rapsoj/g7-compliance).*

*The G7 Compliance Simulator can be accessed [here](https://g7-utoronto.shinyapps.io/compliance-tool/).*
