# AI-skills-zhs 🚀

Custom AI Skills collection for **Google Antigravity**, **Gemini CLI**, and compatible AI coding assistants.

যেকোনো পিসিতে এক ক্লিকে বা একটি কমান্ড দিয়ে এই স্কিলগুলো ইনস্টল করে ব্যবহার করা যাবে।

---

## 📦 অন্তর্ভুক্ত স্কিলসমূহ (Included Skills)

| Skill | বিবরণ (Description) |
|---|---|
| **`bd-business-growth-research`** | **Bangladesh Business Growth Strategist**<br>বাংলাদেশ-কেন্দ্রিক অনলাইন, অফলাইন, রিটেইল, ই-কমার্স ও B2B ব্যবসার মার্কেট রিসার্চ, কম্পিটিটর অ্যানালাইসিস, মেটা/ফেসবুক অ্যাডস, গুগল অ্যানালিটিক্স ৪ (GA4), এসইও (SEO), প্রাইসিং এবং বিজনেস গ্রোথ স্ট্র্যাটেজি। |
| **`elementor-ai-developer`** | **WordPress & Elementor Pro Developer Skill**<br>Elementor Pro, Hello Elementor, responsive CSS, WooCommerce, JetEngine, custom code standards, design system tokens, intake templates এবং QA acceptance checklists। |
| **`gutenberg-ai-developer`** | **WordPress Gutenberg & Block Editor Developer Skill**<br>WordPress Block Editor, Full Site Editing (FSE), কাস্টম ব্লক ডেভেলপমেন্ট, `theme.json`, ব্লক প্যাটার্ন/টেমপ্লেট, ডাইনামিক ডেটা, ইন্টারঅ্যাক্টিভিটি, সিকিউরিটি, অ্যাক্সেসিবিলিটি এবং টেস্টিং গাইড। |
| **`whatifverse-video-polish`** | **YouTube Video Polish Skill**<br>[What If Verse Cosmos](https://www.youtube.com/@WhatIfVerseCosmos) চ্যানেলের জন্য ২০–৩০ মিনিটের লং-ফর্ম ভিডিও ক্লিপ পলিশিং, প্যাসিং, সাবটাইটেল/ক্যাপশন, অডিও ব্যালেন্স ও ব্র্যান্ডেড সাবস্ক্রাইব আউট্রো অপ্টিমাইজেশন। |
| **`wordpress-theme-development`** | **WordPress Theme Development Skill**<br>WordPress.org Theme Review Team (TRT) কমপ্লায়েন্ট প্রোডাকশন-গ্রেড ক্লাসিক ও ব্লক/FSE থিম ডেভেলপমেন্টের ফুল গাইড ও স্ট্যান্ডার্ড। |

---

## ⚡ দ্রুত ইনস্টলেশন (Quick Installation on Any PC)

### ১. Windows (সবচেয়ে সহজ পদ্ধতি)

#### অপশন A: ১-ক্লিক ইনস্টলার
১. এই রিপোজিটরি ক্লোন করুন অথবা ZIP ডাউনলোড করে আনজিপ করুন।
২. ফোল্ডারের ভেতরে থাকা **`install.bat`** ফাইলটিতে ডাবল-ক্লিক করুন।
৩. স্বয়ংক্রিয়ভাবে সব স্কিল আপনার পিসির গ্লোবাল Antigravity কনফিগারেশনে সেট হয়ে যাবে!

#### অপশন B: PowerShell কমান্ড
```powershell
git clone https://github.com/zhsaikot/AI-skills-zhs.git
cd AI-skills-zhs
.\install.ps1
```

---

### ২. macOS / Linux

Terminal ওপেন করে রান করুন:
```bash
git clone https://github.com/zhsaikot/AI-skills-zhs.git
cd AI-skills-zhs
bash install.sh
```

---

### ৩. স্পেসিফিক প্রজেক্টে ব্যবহার (Project-Specific / Workspace)

যদি আপনি গ্লোবাল হিসেবে ইনস্টল না করে শুধুমাত্র নির্দিষ্ট কোনো প্রজেক্ট ফোল্ডারে এই স্কিলগুলো ব্যবহার করতে চান:

- **Windows:**
  ```powershell
  # বর্তমান ফোল্ডারে (.agents/skills এ) ইনস্টল করতে:
  .\install.ps1 -Local

  # অথবা নির্দিষ্ট প্রজেক্ট পাথে ইনস্টল করতে:
  .\install.ps1 -Target "D:\path\to\your-project"
  ```

- **macOS / Linux:**
  ```bash
  # বর্তমান ফোল্ডারে:
  bash install.sh --local

  # নির্দিষ্ট প্রজেক্টে:
  bash install.sh --target /path/to/your-project
  ```

---

### ৪. ম্যানুয়াল পদ্ধতি (Manual Copy)

কোনো স্ক্রিপ্ট রান না করে ম্যানুয়ালি ব্যবহার করতে চাইলে:

- **Global Use (পিসির সব প্রজেক্টের জন্য):**
  - **Windows:** `skills/` ফোল্ডারের ভেতরের সব ফোল্ডার কপি করে `%USERPROFILE%\.gemini\config\skills\` এ পেস্ট করুন।
  - **macOS/Linux:** `skills/` এর ভেতরের সব ফোল্ডার কপি করে `~/.gemini/config/skills/` এ পেস্ট করুন।
- **Project Use (নির্দিষ্ট একটি প্রজেক্টের জন্য):**
  - আপনার প্রজেক্টের রুটে `.agents/skills/` ফোল্ডার বানিয়ে সেখানে পছন্দের স্কিল ফোল্ডারটি পেস্ট করুন।

---

## 📁 রিপোজিটরি স্ট্রাকচার (Repository Structure)

```text
AI-skills-zhs/
├── .agents/
│   └── skills/                  # প্রজেক্ট সরাসরি ওপেন করলেই Antigravity অটো-ডিটেক্ট করবে
│       ├── bd-business-growth-research/
│       ├── elementor-ai-developer/
│       ├── gutenberg-ai-developer/
│       ├── whatifverse-video-polish/
│       └── wordpress-theme-development/
├── skills/                      # সোর্স স্কিল লাইব্রেরি
│   ├── bd-business-growth-research/
│   │   ├── README.md
│   │   ├── SKILL.md
│   │   ├── PROMPT-STARTERS.md
│   │   ├── CHATGPT-STARTER-PROMPT.md
│   │   └── references/
│   ├── elementor-ai-developer/
│   │   ├── README.md
│   │   ├── SKILL.md
│   │   ├── examples/
│   │   ├── references/
│   │   └── templates/
│   ├── gutenberg-ai-developer/
│   │   ├── README.md
│   │   ├── SKILL.md
│   │   ├── CHANGELOG.md
│   │   ├── manifest.json
│   │   ├── assets/
│   │   ├── examples/
│   │   └── references/
│   ├── whatifverse-video-polish/
│   │   └── SKILL.md
│   └── wordpress-theme-development/
│       └── SKILL.md
├── install.bat                  # উইন্ডোজের জন্য ডাবল-ক্লিক ইনস্টলার
├── install.ps1                  # উইন্ডোজ PowerShell ইনস্টলার স্ক্রিপ্ট
├── install.sh                   # ম্যাক/লিনাক্স Bash ইনস্টলার স্ক্রিপ্ট
└── README.md                    # গাইড ও ডকুমেন্টেশন
```

---

## 🔍 কীভাবে চেক করবেন স্কিলগুলো কাজ করছে কিনা?

Antigravity বা Gemini CLI চালুর পর এজেন্টকে জিজ্ঞেস করুন:
- `List my available skills` অথবা সরাসরি স্কিলের প্রাসঙ্গিক কাজ করতে বললে এজেন্ট অটোমেটিক এই স্কিলগুলো লোড করে কাজ সম্পন্ন করবে।
