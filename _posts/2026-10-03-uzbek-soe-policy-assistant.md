---
title: "Deploying an AI Policy Assistant to Manage Uzbekistan's State-Owned Enterprises"
description: "An AI policy assistant that helps Uzbekistan's Ministry of Economy and Finance track and manage its 1,917 state-owned enterprises."
image: 
  path: /assets/images/projects/soe-policy-assistant.jpg
  thumbnail: /assets/images/projects/soe-policy-assistant.jpg
  credit:
    name: Shoonyah
    url: https://www.artstation.com/artwork/obYN84
categories: 
  - AI policy assistant
tags:
  - uzbekistan
  - llm
  - platform
  - soe
  - assistant
  - agent
  
last_modified_at: 2026-12-21
---

We built an AI policy assistant for the Ministry of Economy and Finance of the Republic of Uzbekistan to automatically track and manage state-owned enterprises.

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

| **Motivation** | Uzbekistan has 1,917 state-owned enterprises (SOEs) that cannot efficiently be managed by low-resourced government departments |
| **Model** | An AI policy assistant that can track financial developments and provide recommendations on Uzbek state-owned enterprises (SOEs) |
| **Client** | Ministry of Economy and Finance of the Republic of Uzbekistan  |
| **Status** | Complete |
| **Outcome** | Presented UzSOE platform and turned over policy assistant to the Uzbekistan MoEF |

This project came out of the [EA Global](https://jess-rapson.com/updates/2026-05-31-may/) conference in May 2026 (thanks, Swapcard!), where I met an economist from the World Bank who was working with Uzbekistan's [Ministry of Economy and Finance (MoEF)](https://gov.uz/en/imv/pages/vazirlik-haqida). They were helping implement the World Bank's (admittedly [neoliberal](https://www.brettonwoodsproject.org/2019/06/what-are-the-main-criticisms-of-the-world-bank-and-the-imf/)) agenda for reforming Uzbekistan's state-owned enterprises (SOEs), and were interested in what AI could do to help.

It also turned out to be a promising opportunity to try one of the more ambitious project streams I had in mind for the [Algorithmic Governance Foundation](https://algorithmicgovernance.org/): AI policy assistants.

# The Problem

As a former [Soviet state](https://en.wikipedia.org/wiki/Uzbek_Soviet_Socialist_Republic), Uzbekistan has a weird number of [state-owned](https://www.yalejournal.org/publications/how-uzbekistan-can-escape-the-middle-income-trap) industries: 1,917 SOEs, covering 42% of major economic sectors, including many that would normally be strange to run this way, such as agriculture and mining. The main issue with these SOEs is the lack of competition in sectors that would otherwise be quite competitive, leading to abysmal productivity, [rent-seeking](https://en.wikipedia.org/wiki/Rent-seeking) behaviour, and corruption.

While there are certainly ideological factors driving the push for liberalisation, Uzbekistan has good reasons to pursue reforms to this system. The practical difficulty is that keeping track of nearly two thousand enterprises, and deciding which ones need intervention and what kind, is far more than a low-resourced government department can do efficiently.

While the specific context of the SOEs is unique to Uzbekistan, the problem faced by the MoEF can be thought of more generally as an **information synthesis → decision problem**. There is a large corpus of quantitative data and qualitative records (reports, recommendations, statutes, and policy agendas) that must be understood in totality before decisions leveraging all the available information can be made.

# Finding the Right Use Case

The original request from the World Bank/MoEF side was to help "find which SOEs could have the greatest productivity increases from AI", which I felt was a somewhat dubious thing to focus on. Instead, we worked out a better use case: using large language models to help MoEF ministers synthesise large amounts of information on the SOEs (both quantitative and qualitative) and use it to make evidence-based decisions targeting SOE reform.

Language models are certainly "there" in terms of their ability to [retrieve information from documents](https://en.wikipedia.org/wiki/Retrieval-augmented_generation) (a pretty banal use case). The gap lies in retrieving information in a *useful* way. For policymakers, this means making sure the retrieved information is turned into actionable recommendations, in the form of a familiar policy briefing.

So the design goal was simple to state: take everything known about the SOEs (including the existing SOE reform reports) and output specific, actionable recommendations that are in line with World Bank research and within the MoEF's legal mandate.

![no-alignment]({{ '/assets/images/updates/2026/06-june/moef.png' | absolute_url }})
*The model-decision-impact workflow. Data on the SOEs goes in, the model scores each one and drafts recommendations and briefs, and the MoEF stays firmly in charge of the decisions.*

The workflow above is built around the ministry's decisions rather than around the model. The platform ingests SOE registry data, financial statements, governance and audit reports, and sector and news signals. It then refreshes each SOE's profile and scores it on productivity, governance, financial risk and reform progress, before generating recommendations and briefs. Those outputs land in an MoEF decision layer, where reviewers check for priority triggers: low productivity or weak financial performance leads to a performance improvement plan; losses, rising debt or repeated fiscal support lead to a financial recovery review; and governance risks or audit findings lead to a governance intervention. Anything else gets routine monitoring or a summary briefing. Implementation is then tracked, and the whole cycle repeats whenever new data comes in or a review is scheduled.

# Outcome

We presented the resulting UzSOE platform to the MoEF and turned the policy assistant over to the ministry.

# Lessons

The key to success for these kinds of projects, in my experience, is bridging the gap between a "cool, technically interesting project" and something that actually influences decision-making. There is a kind of "tool hell" that developers can end up in when building technical solutions for governments as outsiders: some flashy, potentially even user-friendly product is created, and absolutely no one uses it. This is much to the frustration of the developers, who are deeply convinced that their tool is the solution to every problem and will become infinitely useful if only one more feature is added.

The challenge here was not really technical; it was finding the right workflow in which the tool could actually be useful. That is why the first real decision on this project was to push back on the original request. Ranking SOEs by how much AI could boost their productivity would have produced a list, not a decision. Building around the decisions the MoEF already has to make (which enterprise needs a recovery review, which needs a governance intervention) gives the assistant a place in the ministry's existing process.

More broadly, AI policy assistants (or at least some form of large language model decision assistance) are a direction many public-sector decision-making bodies are already heading in, and I want the AGF to be as close to the forefront of implementation as possible to make sure this is done right. "Done right" includes being honest about whether it is worth it: the real test of a tool like this is a comparison with the next-best alternative (manual, human-led SOE reviews), to see whether the extra effort and [technical debt](https://papers.neurips.cc/paper/5656-hidden-technical-debt-in-machine-learning-systems.pdf) are justified.
