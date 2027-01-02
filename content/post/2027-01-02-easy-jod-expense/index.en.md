---
title: "Build Your Own Expense Tracker with ChatGPT Sites and Google Sheets | Easy Jod Expense"
date: 2027-01-02T00:00:00+07:00
draft: false
slug: "easy-jod-expense"
author: "Suriya Sonphu"
image: cover.jpg
categories:
    - Technology
tags:
    - AI
    - ChatGPT
    - Web App
    - Personal Finance
    - Google Sheets
description: "Turn a simple personal finance idea into a mobile web app, install it on your iPhone or Android home screen, and build your own using a ready-to-copy master prompt."
---

One of my small experiments at the beginning of 2027 was to use AI to create an app that solves a problem in my everyday life.

I wanted to record expenses quickly without going through complicated screens or handing over my financial records without understanding how they are handled. That led to **Easy Jod Expense**, a mobile-first web app that opens from my phone's home screen and stores my expense records in my own Google Sheets.

Rather than distributing my personal app, I would like to share how you can build your own version using ChatGPT Sites and a ready-to-copy master prompt.

<!--more-->

## 1. What can Easy Jod Expense do?

Version 2027.1.0 is a web app focused on **expense tracking**, designed around four tabs on a mobile screen.

- **Record:** Select a date, amount and category; add an optional description and photo.
- **Daily:** Review expenses for a selected date, grouped by category.
- **Dashboard:** See monthly and annual summaries, spending by category, and a 12-month chart in the annual view.
- **Settings:** Customize the wallet name, refresh data, back up Google Sheets, and view the release history.

![Expense entry and daily summary screens of Easy Jod Expense using simulated data](entry-daily.jpg)

*Screenshots captured from the version 2027.1.0 app interface in a mobile-sized browser using entirely fictional data. These are not real financial records or screenshots taken on a physical iPhone.*

![Monthly spending dashboard and twelve-month annual chart using simulated data](dashboard.jpg)

The app also caches recent history locally for quicker startup and keeps a queue of pending records that can be retried when it is opened again. A local save and a successfully synchronized record are not the same thing.

## 2. Why ChatGPT Sites and Google Sheets?

ChatGPT Sites helps turn a description into a web application that can be previewed, refined and deployed. Google Sheets provides a storage layer that I can open, inspect and back up myself.

The concept is straightforward:

**Phone → private web app hosted on ChatGPT Sites → Google Sheets via my authorized connection**

I did not need a full accounting system. I needed something I could use every day, so I started with a few essential features and improved it through actual use.

Keeping permanent records in your own Google Sheets does not mean data never passes through other services. The web app uses an authorized connected account through Sites, and it caches data in the browser. Expense details and attachments may be processed by the services operating the app. Review permissions, data policies and account settings before using sensitive records.

## 3. System Design & Architecture

Before building an app of your own, let's look at the design of Easy Jod Expense version 2027.1.0. The aim is to understand what happens behind the mobile interface, without having to build an entirely new database system.

### 3.1 System Design — Capture to synchronization

![System Design: capture expenses, persist a browser queue, synchronize to Google Sheets, retry on failure and refresh after confirmation](system-design.png)

- **Capture:** The app creates a UUID for a record containing its date, category, amount, description and optional receipt photo.
- **Local Queue:** The pending job is persisted in local storage before the API request. The cache of confirmed records is kept separately from the pending queue.
- **Synchronization:** The app submits the record over HTTPS. If the request fails, it retries while the app is active or when connectivity returns, reusing the UUID to check for a previously saved record.
- **Confirmation & Review:** The queue item is cleared after the write is confirmed. Confirmed records are used for daily totals and monthly and annual dashboard views.

This reduces the risk of duplicate writes, but is not a guarantee of exactly-once delivery under concurrent requests or partial receipt-photo writes. It also does not guarantee synchronization after the app is closed.

### 3.2 Data Fields — What is stored in Google Sheets?

![Data Fields: ten logical fields in Transactions columns A–J, a separate receipt-photo spreadsheet linked by UUID, and wallet name in Settings](data-fields.png)

The main spreadsheet contains a **Transactions (A–J)** tab: ID (UUID), Date (Google Sheets date serial), Type (expense), Category, Description, Amount (number with up to two decimal places), CreatedAt (ISO timestamp), Month (YYYY-MM), Year and Status (`active` or `active-photo`). The field labels are logical names based on the column positions, not a claim about the exact capitalization of the sheet headers.

- **Settings:** Stores the key–value pair for `wallet_name`, allowing the wallet title to be customized.
- **Receipt Photos:** JPEG images are encoded as Base64, split into chunks where needed and stored in a separate private spreadsheet, linked to a transaction through its UUID.
- **Backup:** Copies both spreadsheets to the owner's Google Drive.

For app calculations, amounts are represented as integer cents (satang) to reduce floating-point rounding issues. The Master Prompt below is a starting point for a new app, so it suggests an AttachmentRef field and may use a different schema from this release.

### 3.3 System Architecture — Web app, API and data storage

![System Architecture: mobile web app, private authenticated ChatGPT Site with Worker JSON API, authorized Google Drive/Sheets connector, and the owner's private spreadsheets](system-architecture.png)

The system has four layers:

1. **Client:** Mobile web app launched from a browser or Home Screen icon, with a cache and pending synchronization queue.
2. **Application:** A private ChatGPT Site serves the web assets and a Worker JSON API for validation, reading, saving, removing, retrieving photos, wallet settings, and backups. API requests check authentication and request origin.
3. **Integration:** The Worker calls the authorized Google Drive/Sheets connector to read ranges, batch-update cells and copy files, without embedding passwords or API keys in the web interface.
4. **Data Storage:** The owner's expense spreadsheet, receipt-photo spreadsheet and backup copies in Google Drive.

Creating a Site does not automatically grant runtime access to Google Sheets. Check your own account permissions and verify a test write before using real records. The diagrams describe the released architecture without exposing the private Site URL, spreadsheet IDs, connector identifiers or personal data.

## 4. Do you need ChatGPT Plus?

To **build and publish using ChatGPT Sites** as described here, OpenAI currently lists **Plus, Pro, Business, and Enterprise** as eligible plans (checked January 2, 2027). Workspace permissions may affect availability. Plus is therefore an option for an individual creator, but not the only supported plan.

Building or editing a Site counts toward Codex usage under the applicable plan. Hosting and storage also have usage limits. Check the current conditions before subscribing: [OpenAI's ChatGPT Sites guide](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites).

Adding an existing website to a phone's home screen is a browser feature, not a separate Plus-only capability. Opening a private Site still requires the appropriate access and account.

## 5. Build your own app

1. **Prepare your accounts.** Open ChatGPT on the web or desktop app with Sites available. Connect your own Google Drive/Google Sheets account through Plugins/Apps and review the permissions requested.
2. **Prepare your data store.** Create a new, restricted spreadsheet in your own Drive, for example `My Expense Tracker`, or ask ChatGPT to create one through your connection if supported. The master prompt below includes a suggested schema.
3. **Create the Site.** Start a chat on the web or desktop, select Work if separate tabs appear, or mention `@Sites` with the prompt below. Ask for a preview first.
4. **Test with fictional data.** Add a test expense, check the daily and monthly totals manually, retry after an interrupted connection, and make sure the entry reaches the intended sheet only once. Verify permissions and accuracy before using real records.
5. **Deploy privately.** Once the preview passes your checks, publish as a private Site. Open its URL with your own account. Do not make the Site or spreadsheet public to work around authentication.
6. **Add to the home screen.** Follow the instructions for iPhone or Android below, then launch the icon, add a test expense, and verify the sync status.

If Sites or its connected Google Sheets access is unavailable in your account, ask AI to explain the limitation and create a fictional-data preview first. Do not expose a spreadsheet publicly or put passwords or API keys in the client as a workaround.

## 6. Master prompt (copy and paste)

Change the app name, currency, and expense categories to suit your needs. You do not need access to my personal application or its source repository.

```text
@Sites Build a private, mobile-first personal expense web app
called "Easy Jod Expense" using ChatGPT Sites and Google Sheets
belonging to my own account. Support iPhone and Android.
Use English (or Thai), THB, and Asia/Bangkok by default;
allow the currency and time zone to be configured.

Goal
- Open the app from a home screen icon and record expenses quickly.
- Keep permanent expense records in my own Google Sheets.
- Create a new app for me; do not inherit someone else's data
  or account connections. Do not make the site or sheet public.

Step 1: Check permissions and set up data
- Verify that Sites supports the Google Drive/Sheets connector
  and that my account is authorized to use it.
- Ask me to select or create a new private spreadsheet named
  "My Expense Tracker" through my own authorized connection.
  If automatic creation is unavailable, explain the manual steps.
- Create/use a Transactions tab with columns:
  ID, Date, Type, Category, Description, Amount,
  CreatedAt, Month, Year, Status, AttachmentRef.
  Type = Expense; Date = YYYY-MM-DD; Amount is numeric.
- Use a Settings tab for wallet name, currency and time zone.
- Receipt photos are optional. Store them in authorized private
  storage and write a reference in the row. If that cannot be
  implemented securely, disable the feature and explain why.
- Do not request passwords or embed API keys or tokens in the
  frontend. Validate ownership and permissions in the backend
  and connector. Do not allow users to change an ID to access
  another person's spreadsheet.

Step 2: Design the UI
- Use a simple dark-green and white theme, large touch targets,
  mobile safe areas, and a layout that works with the keyboard.
- Four full-width bottom navigation tabs:
  Record | Daily | Dashboard | Settings.
- Record: date (today by default), amount with two decimals,
  category, optional description and optional attachment.
  Categories: Food & Drinks, Shopping, Utilities, Phone,
  Entertainment, AI, Travel, Other.
  Validate input and prevent duplicate submissions.
- Daily: date picker, total, and entries grouped by category.
  Confirm deletion and validate the original transaction ID.
- Dashboard: current month, selected month, annual view,
  total, average per entry and spending by category donut chart.
  Show a 12-month bar chart ONLY in the annual view, with
  the annual total and current-month highlight in the current year.
  Allow selection or manual entry of a validated calendar year.
- Settings: editable wallet name, refresh, private Drive backup,
  version and release notes.
- Show dismissible toast notifications for success and errors.

Step 3: Make saves reliable
- Derive totals and charts from the confirmed records.
  Calculate monetary values with cent-level precision.
  Prevent duplicate records if a disconnected request is retried.
- Show the form immediately, cache recent history on-device,
  and refresh it after startup.
- Persist pending entries locally before sending, with a unique
  transaction ID. Validate requests and make retries safe.
  Clearly distinguish locally saved, syncing and confirmed states.
- If the app or operating system stops background work, retain
  unsynced entries and retry when the app opens again.
  Do not promise that sync continues after the app is closed.
  Warn users not to clear site data while pending entries remain.
- Do not put real financial data in source code, logs or analytics.
  Keep fictional test data separate from the real spreadsheet.

Step 4: Prepare the mobile web app
- Provide an app name, Apple touch icon and web app manifest
  with 192/512px icons, standalone display and a valid start URL.
- Use HTTPS, verify layouts in mobile viewports, and explain how
  to install via iPhone Safari and Android Chrome, including
  the shortcut fallback where installation is unavailable.
- Verify login and permissions when launched from the home screen.
  Do not claim full offline or push support unless implemented
  and tested.

Step 5: Test and hand over
- Create a preview using fictional data only.
- Check entry creation, reload, totals, year selection, validation,
  offline/retry behavior, duplicate prevention, backup and access.
- Report which checks passed, what still needs physical-device
  testing, and any connector limitations.
- Let me review the preview before deploying.
  After my approval, deploy privately for my account only.
  Return the URL and home screen instructions.
- Do not modify or publish any existing app or spreadsheet
  unless I have confirmed that it belongs to this project.
```

> Treat the prompt as a starting point, not a guarantee that every feature will work. Build incrementally and check the actual outcome before entering real financial information.

## 7. Add the web app to your home screen

### iPhone (Safari)

1. Open **Safari**, visit the deployed Site URL, and sign in if required.
2. Open the page menu or tap the **Share** button.
3. Choose **Add to Home Screen**. If it is not immediately visible, look through the available sharing actions.
4. Enable **Open as Web App** if the toggle is offered, review the app name, then tap **Add**.
5. Launch the new icon from the home screen and test recording and synchronization using fictional data.

Reference: [Apple's Safari iPhone user guide](https://support.apple.com/guide/iphone/bookmark-a-website-iph42ab2f3a7/ios).

### Android (Chrome)

1. Open **Google Chrome** and visit the deployed Site URL.
2. Tap the **⋮** menu beside the address bar.
3. Choose **Install and create shortcut → Install** (or **Install app / Add to Home screen**, depending on the Chrome version).
4. Follow the confirmation screen. If the site cannot be installed as an app, use the **Create shortcut** option where available.
5. Open the icon, sign in if needed, then test saving and synchronization.

Reference: [Google Chrome's Android web app guide](https://support.google.com/chrome/answer/9658361?co=GENIE.Platform%3DAndroid&hl=en).

This approach does not require publishing a native app to the App Store or Play Store. A home screen icon does not, however, give a site every native app capability. Background synchronization and notifications, for example, need separate implementation and testing on your phone.

## 8. A small thought

We do not always need to start with a large application. Sometimes the best way to learn is to choose a small problem in our daily lives and use AI to turn an idea into something genuinely useful.

Making software easier to build does not make quality, privacy and responsibility less important. Start with fictional data, verify the result, and then bring the tool into your everyday life.

**Small progress, every day.**
