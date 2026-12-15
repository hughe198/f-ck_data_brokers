# f*ck_data_brokers.py

[![Tests](https://github.com/gary23w/f-ck_data_brokers/actions/workflows/tests.yml/badge.svg)](https://github.com/gary23w/f-ck_data_brokers/actions/workflows/tests.yml)
[![Stars](https://img.shields.io/github/stars/gary23w/f-ck_data_brokers?style=flat)](https://github.com/gary23w/f-ck_data_brokers/stargazers)
[![Forks](https://img.shields.io/github/forks/gary23w/f-ck_data_brokers?style=flat)](https://github.com/gary23w/f-ck_data_brokers/forks)
[![License](https://img.shields.io/github/license/gary23w/f-ck_data_brokers)](LICENSE)
[![Last commit](https://img.shields.io/github/last-commit/gary23w/f-ck_data_brokers)](https://github.com/gary23w/f-ck_data_brokers/commits/main)

[![Join the Agent Garrett Discord](https://img.shields.io/badge/Discord-Join%20Agent%20Garrett-5865F2?logo=discord&logoColor=white)](https://agent.garrettstimpson.ca/discord)

> **Free and open source, for anyone to use. By using it you accept the [policy](policy.md):** you send the letters and you are responsible for them. The people who make this tool are not responsible for how anyone uses it.

**Meet the privacy desk: the same tool, now with a Gmail cockpit.** This is a local frontend for the existing `f*ck_data_brokers.py` workflow—not an AI agent. It adds Gmail API access to launch paced batches of prepared broker emails, check for replies every five minutes, and sort matched conversations out of Inbox under `Data_brokers`. No AI or model calls, and no MCP connector required: just this repo’s rules and templates, Google OAuth, and Gmail’s own limits. That can make it a lot “free-er” to use, while keeping you in control of when a send batch starts. [See the dashboard guide](#use-the-local-web-dashboard).

![Privacy desk dashboard overview with private totals hidden](screenshots/dashboard-overview.png)

![Colour-coded request status tabs with live counts hidden](screenshots/status-tabs.png)

## Original README introduction

I remove people's data from data brokers. It is one of my main part-time jobs, and it has been a wild ride.

All I want to do is help people. In the world of AI, that has become next to impossible. From where I sit, data brokers have ramped up production almost 1000x since GPT-4 came out. Every scraper got smarter, every profile got fatter, and every "people search" site got a hundred cousins.

Then it hit me: I do not have a trillion dollars. By my rough estimate that is what it would cost in compute to clean up everyone's data for them, properly and automatically. I cannot do it for everyone.

I am fed up with what everyone is put through. So here is my response:

**`f*ck_data_brokers.py`**

One Python file. No dependencies. Free. It runs on your computer, keeps your details on your computer, and makes data brokers delete you.

## Star this repository

Every star is one more person these companies have to answer. The more stars, the sooner they learn their lesson.

It costs you one click. It costs them a compliance department.

## The platinum option: let Agent Garrett do it

This tool is free and always will be. It is also work: nearly 900 companies, their excuses, their forms, their silence, and then next month they collect you again.

[Agent Garrett](https://agent.garrettstimpson.ca/remove) is the service I built to do all of it for you. Set it and forget it (you can do it for free with this tool if you cannot afford the subscription!).

**Persistence is guaranteed.** Agent Garrett does not get bored, does not get tired and does not take "use our form" for an answer. A broker can stall a person. It cannot outlast a machine that never stops asking, and that is how removal happens: not with one letter, but with the one that never stops coming.

## Who these people are

Data brokers are companies you have never heard of. They collect your name, your address, your phone number, your relatives and your habits, without asking. They sell all of it to anyone with a credit card. Then they write "we value your privacy" at the bottom of the page and expect you to keep a straight face.

More than 700 of them signed a government registry admitting, in writing, that selling people is their business. That makes them very easy to find.

## What this does to them

1. Gets the list of registered data brokers. All 600 and more.
2. Writes each one a real legal deletion and opt-out letter in your name, quoting the law where you live.
3. Sends the letters from your own free mailbox, or hands them to you ready to send.
4. Reads what they write back and tells you which excuse it is and what to answer.
5. Chases the ones that go quiet and tells you where to file a complaint about the ones that refuse.

The tool is rude about data brokers. The letters are not. They are firm, correct and legal, because the goal is to leave a broker with nothing to hide behind.

## What you need

- Python 3.8 or newer. Check with `python --version`. If you do not have it, get it free from [python.org](https://www.python.org/downloads/).
- An email address. A free one is fine.

That is all. No account, no subscription, no AI required.

## Use it without AI

Download the ZIP (the green **Code** button, then **Download ZIP**), unzip it, open a terminal in that folder, and run:

```
python fuck_data_brokers.py
```

You get a menu. Go down the list:

1. **Set up or edit your details.** Enter your name and email and choose the jurisdiction for your request. You can also provide [other emails brokers may know](#can-i-use-hide-my-email-for-broker-replies), a city, town or village, a county or other region, and a country or territory.
2. **Get the list of data brokers.**
3. **Write the deletion letters.** It writes 20 at a time.
4. **Send them.** See below.
5. Come back when a broker answers, and pick **A broker answered. What now?** Paste the reply. It tells you what they are up to and writes your answer.
6. Now and then, pick **Chase the quiet ones**. They will be quiet. They are counting on you giving up.

In menu option 2, choose a geographic region to list its brokers, or select all brokers. Entries without recorded regional coverage have their own option.

Every menu item is also a command, if you prefer: `python fuck_data_brokers.py --help`.

`list` shows every request on one line: its reference, when it went, where it stands, the company, and the company's own number for it once a reply gives one. A follow-up or a complaint that quotes their number shows the request reached them. To share the list, `list --hide` leaves out the companies and their numbers.

**Or install it** with pip, lists included:

```
pip install fuck-data-brokers
```

Then type `fuck-data-brokers` wherever this page says `python fuck_data_brokers.py`. Update with `pip install -U fuck-data-brokers`.

## Sending the letters, for free

You do not need to pay for an email service. Pick whichever is easier.

**The send page (no setup at all).** After writing letters, the tool gives you a page called `send.html`. Open it in your browser. Each letter has a button that opens it in your email, already addressed and written. Press send. Next. If the button does not open your email, the page also has copy buttons for the address, the subject and the letter. When you are done, run `python fuck_data_brokers.py sent all` so the clock starts.

**Let the tool send them.** Run `python fuck_data_brokers.py send`. It sends through your own mailbox and knows the settings for Gmail, Outlook, Yahoo and iCloud. It asks for an *app password*, which you create in your email account's security settings after turning on two-step sign-in. The password is used once and never saved.

A separate mailbox can keep replies out of your main inbox. [Using Hide My Email or another alias?](#can-i-use-hide-my-email-for-broker-replies)

## Use the local web dashboard

The optional dashboard puts your existing requests in a local browser interface. It can send prepared letters through Gmail and look for replies that contain the request reference. The server listens only on `127.0.0.1`.

> **A note from me:** I built this frontend as a local control panel for the existing request tracker. It does not use AI to write, read, classify, or send email; letters come from this repository’s templates and rules. When I connect Gmail, the app uses Google OAuth and the Gmail API to send messages, look for matching replies, and manage the `Data_brokers` label and Inbox status. Gmail access is limited to the scopes and actions described below, and the OAuth token is stored on this computer.

1. In Google Cloud Console, create an OAuth client ID for a **Web application**, add `http://127.0.0.1:8765/oauth/callback` as an authorised redirect URI, and enable the Gmail API. For a personal local app in Testing mode, add your Google account as a test user.
2. In PowerShell, set the OAuth client values for this terminal, then start the dashboard:

```
$env:FDB_GOOGLE_CLIENT_ID = "your-client-id"
$env:FDB_GOOGLE_CLIENT_SECRET = "your-client-secret"
python -m fuck_data_brokers.web
```

Open the local page and choose **Connect Gmail**. Google asks for permission to send and read mail, and to manage labels so tracked broker messages can be organized. The token is stored in your local `FDB_HOME` folder (or `~/.fuck_data_brokers`) with restricted file permissions. Each letter is sent only when you press its send button. The app requests gmail.modify to apply the Data_brokers label and archive matched replies. Click Update Gmail access after adding the scope in Google Auth Platform. The connected Gmail address must match the sender address in your profile. Tailwind styling is loaded from its CDN, so the page needs an internet connection for those styles.

The dashboard’s **Gmail setup guide** link walks through creating the OAuth client, adding the local redirect URI, and setting the client ID and secret in PowerShell.

The dashboard also has a paced batch button: it sends prepared letters one per minute, up to 450 messages in the previous day. The cap checks both the local tracker and Gmail's Sent folder, so mail sent elsewhere from the same Gmail account counts too. If the daily cap is reached, start another batch after enough time has passed. Pacing and the cap reduce sudden bursts but cannot guarantee Gmail will accept every message or keep it out of spam; Gmail applies its own sending and abuse checks.

The dashboard reports when Gmail accepted a message and when a matched reply was processed. Gmail does not provide a general read receipt; acceptance by Gmail alone does not prove delivery.

The Gmail panel has a **Create Data_brokers label and sort mail** button. It labels tracked sent broker conversations and trusted matched replies, and removes the Inbox label from the entire conversation so it appears under **Data_brokers** rather than Inbox. Dashboard-sent messages are labelled automatically; tracked messages sent manually are picked up when you check replies. New matched replies are labelled and archived automatically every five minutes while the dashboard is running, or when you choose **Check replies**. In the request table, **Gmail** opens a sent conversation (or searches Gmail by the request reference for messages sent manually), and **Forms to fill** filters requests that are waiting for a form submission. **Open form** uses the broker form link already recorded for that request. After you submit it, check **I've filled out the form** to record the submission and start the response clock. The request becomes sent and waiting; it is marked done only after the broker says it deleted your data or found no record.

## Put it on a schedule

One command does everything that needs no decision from you:

```
python fuck_data_brokers.py auto
```

It refreshes the broker list, writes the next 20 letters, writes reminders for brokers that are late, and rebuilds your send page. Run it as often as you like; it never writes to the same broker twice. Add `--send` and it also sends, using the app password in the `FDB_SMTP_PASS` environment variable.

Run it once a week and the whole list is covered in a few months without you thinking about it. On Linux or macOS, add a line to your crontab. On Windows, create a weekly task in Task Scheduler that runs the same command.

```
0 9 * * 1  python3 /path/to/fuck_data_brokers.py auto
```

It can read the replies too. `python fuck_data_brokers.py inbox`, or `auto --inbox`, signs in to your mailbox with the same app password, only looks, and acts only on mail from the broker's own domain that names your request. No app password? Paste each reply into `reply`.

## When a broker says "use our form"

Some will not act on an email. They want you on their web form, behind a CAPTCHA, because a company that scrapes the internet with bots would like to be sure you are not a bot.

Run `python fuck_data_brokers.py forms`. You get a page with a link to each broker's own form and copy buttons for exactly what to paste. You fill it in, you do the CAPTCHA, you press submit. Then tell the tool: `python fuck_data_brokers.py sent req-1a2b3c4d`.

Before you open one, `python fuck_data_brokers.py checkform req-1a2b3c4d` reads the form and tells you what it would take from you: what is required, what you can leave empty, and whether it insists on anything your letter never gave them, like a phone number, street address, birthday or ID. It reads the page only from the broker's own website or a known privacy form service (OneTrust, Google Forms and the like), with no cookies and nothing about you, and fills in nothing. When a reply says "use our form" and links to it, that link is the one kept.

If your network requires an HTTPS proxy for a site, the tool skips that form check. It cannot verify which address the proxy would contact. You can still open the form yourself.

If a form demands a photo of your ID, close the tab. They sell personal data. They are not getting more of it from you.

Then tell the tool, so the request does not die there:

```
python fuck_data_brokers.py noid req-1a2b3c4d
```

The request carries on in writing without the form. See [What happens when I refuse to send ID?](#what-happens-when-i-refuse-to-send-id)

## Use it with your AI

The tool is also an MCP server, so an AI assistant that supports MCP can do the boring part for you. Add this to your AI app's MCP settings, with the real path to the file:

```json
{
  "mcpServers": {
    "fuck_data_brokers": {
      "command": "python",
      "args": ["/path/to/fuck_data_brokers.py", "mcp"]
    }
  }
}
```

Then say: *"Use fuck_data_brokers to get me deleted from data brokers."*

Your AI will ask who you are, fetch the broker list, write the letters, read the replies you give it, and write the answers. It is told to ask you before sending anything, never to invent your details, never to send an ID, and never to click a link from a broker.

If your AI has a browser, it can fill in a broker's form while you watch. You still do the CAPTCHA and press submit yourself.

They used AI to build a file on you. Use AI to make them delete it.

## What the excuses mean

| They say | It means | The tool does |
|---|---|---|
| "Your data has been deleted" | They say it is done | Closes the request |
| "We found no records" | They hold nothing on you | Closes the request |
| "We received your request" | A robot said hello | Keeps the clock running |
| "Please send your ID" | A seller of personal data wants more personal data | Writes a refusal |
| "Use our form" | They prefer a CAPTCHA to a letter | Puts it on your forms page |
| "Click this link to confirm" | Maybe real, maybe not | Tells you to check where the link goes; never clicks it |
| "We need more details" | Same trick, different wording | Writes a refusal |
| "We cannot process this" | They refused and hoped you would go away | Writes one answer, then a final notice |

A broker that refuses twice gets a final notice with seven days to act. After that, the tool tells you which privacy regulator takes complaints for your law and how to file. Regulators read those.

## What it will never do

- Send your street address, your birthday or your ID.
- Click a link in a broker's email.
- Get past a CAPTCHA for you.
- Write to a broker twice with the same request.
- Tell you that you are deleted when all it knows is that a letter was sent.

## Where it works

The letter quotes the law of the place you live. You pick it once, in setup.

| You live in | The letter quotes | Who takes complaints |
|---|---|---|
| California | California Consumer Privacy Act | California Privacy Protection Agency |
| New Jersey | New Jersey Data Privacy Act | New Jersey Division of Consumer Affairs |
| Virginia | Virginia Consumer Data Protection Act | Virginia Attorney General |
| Minnesota | Minnesota Consumer Data Privacy Act | Minnesota Attorney General |
| Nebraska | Nebraska Data Privacy Act | Nebraska Attorney General |
| New Hampshire | RSA 507-H, Expectation of Privacy | New Hampshire Attorney General |
| Oregon | Oregon Consumer Privacy Act | Oregon Department of Justice |
| Delaware | Delaware Personal Data Privacy Act | Delaware Department of Justice |
| Montana | Montana Consumer Data Privacy Act | Montana Office of Consumer Protection |
| Iowa | Iowa Code chapter 715D | Iowa Attorney General |
| Texas | Texas Business and Commerce Code chapter 541 | Texas Attorney General |
| Utah | Utah Consumer Privacy Act | Utah Division of Consumer Protection |
| Indiana | Indiana Code article 24-15, Consumer Data Protection | Indiana Attorney General |
| Kentucky | KRS 367.3611 to 367.3629 | Kentucky Attorney General |
| Maryland | Maryland Online Data Privacy Act | Maryland Attorney General's Consumer Protection Division |
| Rhode Island | Rhode Island Data Transparency and Privacy Protection Act | Rhode Island Attorney General |
| Colorado | Colorado Privacy Act | Colorado Attorney General |
| Connecticut | Connecticut Data Privacy Act | Connecticut Attorney General |
| Tennessee | Tennessee Information Protection Act | Tennessee Attorney General |
| Another US state | Your state's privacy law | Your state attorney general |
| Canada, outside Quebec | PIPEDA | Office of the Privacy Commissioner of Canada |
| Quebec | Law 25 | Commission d'accès à l'information |
| European Union, Norway, Iceland or Liechtenstein | GDPR, Articles 17, 19 and 21 | Your national data protection authority |
| United Kingdom | UK GDPR, Articles 17, 19 and 21 | Information Commission's Office (ICO) |
| Brazil | LGPD, Article 18 | ANPD |
| Australia | Privacy Act 1988, Australian Privacy Principles 7 and 11 | Office of the Australian Information Commissioner |
| New Zealand | Privacy Act 2020, information privacy principles 3A, 6, 9, 10 and 11 | Office of the Privacy Commissioner |
| Switzerland | Federal Act on Data Protection, Articles 25, 30 and 32 | Federal Data Protection and Information Commissioner |
| Mexico | LFPDPPP, Articles 7 and 24 | Secretaría Anticorrupción y Buen Gobierno |
| South Africa | POPIA, sections 11 and 24 | Information Regulator |
| Japan | Act on the Protection of Personal Information, Articles 27 and 35 | Personal Information Protection Commission |
| Chile | Law 19.628, Articles 3, 4 and 12 | A civil court (Chile's data protection agency starts in October 2027) |
| Argentina | Law 25,326, Articles 16 and 27 | Agencia de Acceso a la Información Pública |
| Colombia | Law 1581 of 2012, Articles 8 and 15 | Superintendencia de Industria y Comercio |
| Ecuador | Organic Law on Personal Data Protection, Articles 15 and 16 | Superintendencia de Protección de Datos Personales |
| Peru | Law 29733 and its Regulation, Article 26.5 | Autoridad Nacional de Protección de Datos Personales |
| Uruguay | Law 18,331, Articles 15 and 21 | Unidad Reguladora y de Control de Datos Personales |
| Israel | Protection of Privacy Law, sections 13 and 17F | Privacy Protection Authority |
| Anywhere else | The broker's own privacy policy | No route configured in this tool |

**In the EU, UK or Brazil?** The broker list comes from US registries, because the US is where brokers are made to register. Your law still reaches them: the GDPR covers a company outside the EU that offers services to people in the EU or tracks what they do there (Article 3(2)), the UK GDPR does the same for people in the UK (Article 3(2)), and Brazil's law covers a company that processes the data of people in Brazil (Article 3). Add any broker from your own country with the `add` command.

**In Australia?** Australian law has no general right to have your data deleted yet. The letter uses what the law does give you: Australian Privacy Principle 7.6 lets you tell a company to stop sending you direct marketing, to stop using or disclosing your details to help others market to you, and to name where it got them; it must do so free and within a reasonable period, which the regulator generally treats as 30 days. The letter also withdraws your consent, and asks the broker to destroy or de-identify what it no longer needs, which APP 11.2 requires. Most businesses with turnover of $3 million or less are outside the Privacy Act, but not one that trades in personal information without consent (section 6D(4)). A company outside Australia is covered only if it carries on business in Australia (section 5B), and many brokers on the US registries do not; for those the letter is a request, not a demand. Add any Australian broker with the `add` command.

**In California?** Use the state's own free service too: [DROP](https://privacy.ca.gov/drop/). One request there reaches every broker registered in California, and they have to check it again at least every 45 days. This tool still covers brokers registered elsewhere, and it reads and answers what brokers write back.

## Questions people ask

### Can I use Hide My Email for broker replies?

Yes, if you can send from that address and receive replies there. A new alias can keep replies separate, but a broker searching for it may miss a record filed under an older address. If the broker already knows an alias, you can give that alias without adding your main inbox.

1. In setup, enter the address you will send from and check for replies.
2. Under **Other emails brokers may have**, enter only the addresses you want the broker to look up. You can separate them with commas.
3. If the first address is new and only for these requests, answer **yes** when asked. This option appears after you enter another address.

**The broker can see both the sender and the addresses in the letter.** With only one address, the tool uses it for matching too. Review a draft before you send it.

[Apple’s Hide My Email](https://support.apple.com/en-ca/guide/iphone/iphf277f837e/ios) can forward replies. Check the **From** field when sending manually. For automatic sending, use a mailbox that lets the tool send from the address you chose over SMTP. Forwarding alone is not enough.

### Am I handing my details to brokers who never heard of me?

Sometimes, yes. That is the honest trade-off, and you should make it with your eyes open.

A deletion request has to say who you are, or the broker cannot find you. Some of the companies on the list will hold nothing on you until your letter arrives. Here is what the tool does about it:

- **What a letter includes:** your name and email address, plus any other emails and location details you supplied. You can leave the locality, region and country or territory blank. No street address, no birthday, no phone number, no ID.
- **Every letter tells the broker** not to use those details for anything except the request.
- **You choose who gets a letter.** Look before you write, write to some, leave others out:

```
python fuck_data_brokers.py find "people"
python fuck_data_brokers.py letters --match "people"
python fuck_data_brokers.py skip "advertising"
```

- **Want to avoid all app and platform entries (`app-*`, such as X (Twitter), Discord, Spotify)?** Plain `letters`, `forms` and `auto` already leave them alone, and turning them off stops new letters and forms even with `--match` (requests already sent carry on):

```
python fuck_data_brokers.py apps off
python fuck_data_brokers.py apps on
```

- **The law is on your side, up to a point.** In California, information a business collects to verify your request may be used only for that (Civil Code 1798.130(a)(7)). In the EU and UK, the general rule that data is used only for the purpose it was given for applies here too (GDPR and UK GDPR Article 5(1)(b)). Neither stops a dishonest company. Both give you something to complain about.

If you want to be careful, start with the brokers most likely to have you, such as the people-search sites, and skip the rest.

### What happens when I refuse to send ID?

The broker will try to treat that as the end of the matter. It is not.

Run `noid` with the request's reference and the tool keeps going:

1. It writes to the broker's privacy address, says you will not send an identity document, and asks them to verify you from what they already hold. At the very least it asks them to stop selling and sharing your data, which gives nothing away to the person asking.
2. If they refuse again, they get a final notice with seven days to act.
3. After that, the tool tells you which regulator takes complaints for your law and how to file.

A broker that publishes no email address and whose only form demands ID has refused you by design. For those, the tool goes straight to step 3.

One fair point for the brokers: a company with real doubts about who is asking may ask for something more to confirm it (in the EU and UK, GDPR and UK GDPR Article 12(6)). That is not the same as demanding a photo of your passport. In California, a business may not require a verified request at all for an opt-out of sale or sharing (11 CCR section 7026).

### Does it actually get me deleted?

It gets the request made properly, answered, chased and escalated. You have to take the broker's word for whether it really deleted you, and the tool says so: it reports "they say deleted", not "deleted".

## Where your data lives

In one file, `state.json`, in a folder called `.fuck_data_brokers` in your home directory. Letters waiting to be sent are in `outbox` beside it. Nothing is uploaded anywhere. Delete the folder and it is gone.

To keep it somewhere else, set the `FDB_HOME` environment variable to a folder. One folder per person lets one copy of the tool look after a whole household: run it with each person's folder in turn, or give each person their own entry in your AI's MCP settings with `"env": {"FDB_HOME": "/path/to/their/folder"}`. The letters are written in that person's own name, so send them from that person's own mailbox.

## The broker list

The list comes from official public registries, where companies have to register as data brokers:

- the [California Privacy Protection Agency](https://cppa.ca.gov/data_broker_registry/)
- the [Oregon Division of Financial Regulation](https://dfr.oregon.gov/business/licensing/data-broker-registry)
- the [Texas Secretary of State](https://texas-sos.appianportalsgov.com/data-broker-registry)

Together that is more than 700 companies. You do not have to live in any of those states to write to them. A company registered in more than one place is written to once.

A job in this repository checks California's registry every hour. When a new broker registers there, it is on the list within the hour, and the commit says who it was. Oregon and Texas do not allow programs to fetch their lists, so those are downloaded by hand from the official pages and added with `update-list --from`.

The tool also fetches California's live registry when you ask for the list. A copy of everything, `brokers.json`, ships with the tool.

**Know a broker that is on no registry?** Open an issue with its name, its privacy page or privacy email, and a link showing that it sells or shares personal information. Reviewed reports go into `more_brokers.json`. Nothing gets on the list because a program guessed.

You can also add any broker for yourself:

```
python fuck_data_brokers.py add "Some Broker" privacy@somebroker.example
```

## Contributing

Two kinds of help are worth the most:

- **A place that is missing.** Adding a law is a few lines in one file: an entry in `PLACES`, the letter wording in `LAW_TEXT`, the complaint route in `REGULATOR`, and a test. Quote the law's own text and link to it. Wording from memory will not be merged.
- **A registry that is missing.** If your country or state publishes a list of data brokers, open an issue with the link. If its website allows programs to fetch the file, it can be checked every hour.

Know a broker that is on no registry? See [The broker list](#the-broker-list).

This repository looks after itself:

- **Every hour** it checks for newly registered brokers and commits them.
- **Every push and pull request** runs the tests on Linux, Windows and macOS. The tests include a leak check, so a change that adds a path from someone's computer, a real email address, a phone number or a key cannot be merged.
- **Every month** it opens an issue if a hand-kept registry list has gone stale.
- **Every week** it checks whether the parts its jobs are built from have newer versions.

## Tests

```
python -m unittest
```

They use made-up people and brokers. Nothing is sent and nothing is downloaded.

## License

MIT. Take it, change it, share it. The broker list is a public record published by the State of California and is not covered by this license.

From data brokers with love.

## Policy

**By using this tool you accept the [policy](policy.md). Please read it.** In short:

- It is free, open source, and comes with no warranty or promise of any kind.
- It is not legal advice.
- You send the letters, in your own name, from your own mailbox. You alone are responsible for them.
- The people who make this tool never see your details, your letters, your passwords or the replies you get.
- The people who make this tool are not responsible for how anyone uses it.

The policy covers every version since the first release on 26 November 2026, and every version after it.

## F*ck with Data Brokers

Deleting is one half. The other half is feeding them garbage.

Pick a persona, and a browser on your computer quietly reads that made-up person's favourite sites for a few minutes. The trackers on those pages file your connection under the wrong hobbies. Tonight you collect vintage tractors.

```
python fuck_data_brokers.py persona
python fuck_data_brokers.py persona run tractor
```

- **Five personas come with it:** Weekend Angler, Sourdough Zealot, Backyard Astronomer, Vintage Tractor Collector, Devoted Birdwatcher.
- **Make your own.** `persona template` prints one to fill in, `persona add myfile.json` takes it in. A persona is a name and a list of pages, nothing else. Good ones are welcome as pull requests.
- **Let it pile up.** Once is a blip. Put `persona run tractor` on a schedule; `persona status` shows what you have worn.
- **It needs** Chrome, Edge, Brave or Chromium. It uses a separate browser profile of its own, so your everyday browser, cookies and logins are never touched.
- **It never** clicks, types, signs in or downloads, and it leaves alone any site whose robots file refuses automated visits.
- **If the rules cannot be checked safely**, the persona skips the site. This includes sites that require an HTTPS proxy, point to a private address or redirect the robots request more than five times.

It is not a perfect answer. It cannot change a record a broker holds under your name, and nobody can measure how much it muddies the rest. Ads and prices on your connection may start to follow the persona, so pick a harmless one. The letters delete. This is noise.

[![f-ck_data_brokers MCP server](https://glama.ai/mcp/servers/gary23w/f-ck_data_brokers/badges/score.svg)](https://glama.ai/mcp/servers/gary23w/f-ck_data_brokers)
