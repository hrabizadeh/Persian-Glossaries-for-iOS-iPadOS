# Persian English Dictionary for macOS

A free Persian–English glossary for Apple's **Dictionary** app and **Look Up**:
about 156,000 English headwords with Persian meanings, subject labels,
part-of-speech tags, and related phrases. The tooling is open source; the
dictionary content belongs to the original authors.

[فارسی](#fa) · [Install](#install) · [Contribute](CONTRIBUTING.md) · [Credits](CREDITS.md)

![Screenshot](docs/images/hero-dark.png)

## What it is

- A native `.dictionary` bundle for macOS. Works offline in Dictionary.app and
  in the system Look Up panel.
- English headwords with Persian meanings, related phrases, and subject labels.
- Right-to-left Persian layout, system fonts, light and dark appearance.
- Built from the Babylon Persian–English glossaries. The content belongs to the
  original authors; see [CREDITS.md](CREDITS.md).

## Install

### Homebrew (recommended)

```sh
brew install --cask ehsania/glossaries/persian-english-glossary
```

> The tap will be published with the first release. Until then, use the manual
> install below.

### Manual

1. Download `Persian-English-Dictionary.dmg` from
   [Releases](https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary/releases).
2. Open the DMG and follow the instructions. Move the dictionary into
   `~/Library/Dictionaries` (or use **Dictionary → File → Open Dictionaries
   Folder**).
3. Open **Dictionary → Settings** and enable **Persian English Dictionary**.
4. If Look Up still shows an older build, quit Dictionary and the host app,
   then reopen them.

### System-wide (optional, admin)

Dictionary.app also reads `/Library/Dictionaries`, which makes the dictionary
available to every user on the Mac. If that folder does not exist, create it,
then copy the bundle from the mounted DMG:

```sh
cd "/Volumes/Persian English Dictionary"
sudo mkdir -p /Library/Dictionaries
sudo ditto *.dictionary /Library/Dictionaries/
```

The DMG has no system-wide drop target; the commands above copy the bundle
from the mounted volume.

### iPhone and iPad

iOS and iPadOS cannot install Apple `.dictionary` bundles, so this dictionary
cannot be added to the system **Look Up** panel there. There are two ways to
use it instead.

#### The app

[`ios/`](ios) contains a native app for iPhone and iPad (iOS/iPadOS 17 or
later). It works offline, searches English words and Persian meanings, and
links related words. It is not on the App Store; install it with a Mac and
Xcode 16 or later:

1. Run `make ios-db` to build the dictionary database (needs only Python 3).
2. Open `ios/PersianDictionary.xcodeproj` in Xcode.
3. Under **Signing & Capabilities**, choose your team and, if Xcode asks for
   it, a unique bundle identifier.
4. Select your device and press **Run**.

#### StarDict export for other dictionary apps

1. Get `Persian-English-Dictionary-StarDict.zip`: run `make stardict` (needs
   only Python 3; the file is written to `dist/`), or download it from
   [Releases](https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary/releases)
   if the release includes it.
2. Copy it to the device with AirDrop or iCloud Drive.
3. Import it into an app that reads StarDict, such as
   [Dicty](https://apps.apple.com/us/app/dicty/id969045273),
   [Alpus](https://apps.apple.com/us/app/alpus/id1054362605), or
   [Dictionary Universal](https://apps.apple.com/us/app/dictionary-universal/id312088272).
   If the app does not accept a zip, unzip it in **Files** and import the
   folder with the `.ifo`, `.idx`, and `.dict` files.

These apps are independent of this project.

## Build from source

Building requires Apple's
[Dictionary Development Kit](https://developer.apple.com/download/all/) and
macOS.

```sh
make build     # compile the dictionary
make install   # copy it to ~/Library/Dictionaries
make stardict  # StarDict zip for iPhone and iPad (no DDK needed)
make ios-db    # database for the iPhone and iPad app (no DDK needed)
make dist      # zip + dmg + StarDict zip + SHA256SUMS in dist/
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the data layout and validation.

## Contribute

Corrections and additions are welcome. Start with
[CONTRIBUTING.md](CONTRIBUTING.md). Small fixes can be reported with the issue
templates.

## Credits and license

- Dictionary **content** belongs to the original glossary authors. This project
  owns only the tooling, CSS, cleanup, and structure. See
  [CREDITS.md](CREDITS.md).
- Tooling and documentation: MIT, © 2026 Ali Ehsanfar — [LICENSE](LICENSE).
- Upstream conversion license: [LICENSE-upstream](LICENSE-upstream).

---

<div dir="rtl" lang="fa">

<a id="fa"></a>

# فرهنگ انگلیسی–فارسی برای دیکشنری مک

واژه‌نامهٔ آزاد انگلیسی–فارسی برای برنامهٔ **Dictionary** و **Look Up** در مک:
حدود ۱۵۶٬۰۰۰ سرواژهٔ انگلیسی با معنی فارسی، برچسب حوزه، نقش دستوری و عبارت‌های
مرتبط. ابزارها متن‌باز هستند؛ محتوای واژه‌نامه متعلق به نویسندگان اصلی است.

[English ↑](#persian-english-dictionary-for-macos) · [نصب](#نصب) ·
[مشارکت](CONTRIBUTING.md) · [اعتبارها](CREDITS.md)

![Screenshot](docs/images/hero-dark.png)
## این چیست؟

- بستهٔ بومی `.dictionary` برای مک؛ آفلاین در Dictionary و Look Up کار می‌کند.
- سرواژه‌های انگلیسی با معنی فارسی، عبارت‌های مرتبط و برچسب حوزه.
- چیدمان راست‌به‌چپ، فونت‌های سیستمی، پشتیبانی از حالت روشن و تاریک.
- برگرفته از واژه‌نامه‌های فارسی–انگلیسی Babylon. محتوا متعلق به نویسندگان
  اصلی است؛ [CREDITS.md](CREDITS.md) را ببینید.

## نصب

### Homebrew (پیشنهادی)

```sh
brew install --cask ehsania/glossaries/persian-english-glossary
```

> مخزن tap همراه با اولین انتشار منتشر می‌شود. تا آن زمان از نصب دستی استفاده
> کنید.

### نصب دستی

۱. فایل `Persian-English-Dictionary.dmg` را از
[Releases](https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary/releases)
دانلود کنید.
۲. فایل DMG را باز کنید و راهنمای آن را دنبال کنید. واژه‌نامه را به
`~/Library/Dictionaries` منتقل کنید (یا از **Dictionary → File → Open
Dictionaries Folder** استفاده کنید).
۳. در **Dictionary → Settings** واژه‌نامهٔ **Persian English Dictionary** را
فعال کنید.
۴. اگر Look Up نسخهٔ قدیمی را نشان می‌دهد، Dictionary و برنامهٔ میزبان را
ببندید و دوباره باز کنید.

### نصب سیستمی (اختیاری، نیازمند مدیر)

برنامهٔ Dictionary از پوشهٔ `/Library/Dictionaries` هم می‌خواند؛ در این حالت
واژه‌نامه برای همهٔ کاربران مک در دسترس است. اگر این پوشه وجود ندارد، اول آن را
بسازید و بعد بسته را از DMG بازشده کپی کنید:

```sh
cd "/Volumes/Persian English Dictionary"
sudo mkdir -p /Library/Dictionaries
sudo ditto *.dictionary /Library/Dictionaries/
```

DMG برای نصب سیستمی مقصد کشیدن ندارد؛ دستورهای بالا بسته را از والیوم بازشده
کپی می‌کنند.

### آیفون و آیپد

iOS و iPadOS بستهٔ `.dictionary` اپل را نصب نمی‌کنند؛ پس نمی‌توان این واژه‌نامه را
به پنل **Look Up** سیستم در آن‌ها اضافه کرد. به‌جای آن دو راه دارید.

#### برنامهٔ آیفون و آیپد

پوشهٔ [`ios/`](ios) یک برنامهٔ بومی برای آیفون و آیپد دارد (iOS/iPadOS 17 به بعد).
این برنامه آفلاین کار می‌کند، هم واژه‌های انگلیسی و هم معنی‌های فارسی را جست‌وجو
می‌کند و به واژه‌های مرتبط پیوند می‌دهد. برنامه در App Store نیست؛ برای نصب به مک
و Xcode 16 یا جدیدتر نیاز دارید:

۱. با `make ios-db` پایگاه دادهٔ واژه‌نامه را بسازید (فقط Python 3 لازم دارد).
۲. فایل `ios/PersianDictionary.xcodeproj` را در Xcode باز کنید.
۳. در **Signing & Capabilities** تیم خود را انتخاب کنید و اگر Xcode خواست، یک
شناسهٔ یکتا (bundle identifier) بگذارید.
۴. دستگاه خود را انتخاب کنید و **Run** را بزنید.

#### خروجی StarDict برای برنامه‌های دیگر

۱. فایل `Persian-English-Dictionary-StarDict.zip` را با `make stardict` بسازید
(فقط Python 3 لازم دارد و فایل در `dist/` ساخته می‌شود) یا اگر در
[Releases](https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary/releases)
موجود است، دانلود کنید.
۲. آن را با AirDrop یا iCloud Drive به دستگاه منتقل کنید.
۳. آن را در برنامه‌ای که StarDict می‌خواند وارد کنید، مثل
[Dicty](https://apps.apple.com/us/app/dicty/id969045273)،
[Alpus](https://apps.apple.com/us/app/alpus/id1054362605) یا
[Dictionary Universal](https://apps.apple.com/us/app/dictionary-universal/id312088272).
اگر برنامه فایل zip را نمی‌پذیرد، آن را در **Files** باز کنید و پوشهٔ شامل
فایل‌های `.ifo`، `.idx` و `.dict` را وارد کنید.

این برنامه‌ها مستقل از این پروژه‌اند.

## ساخت از منبع

ساخت نیاز به
[Dictionary Development Kit](https://developer.apple.com/download/all/)
اپل و macOS دارد.

```sh
make build
make install
make stardict  # آیفون و آیپد؛ بدون نیاز به DDK
make ios-db    # پایگاه دادهٔ برنامهٔ آیفون و آیپد
make dist
```

راهنمای ساختار داده و اعتبارسنجی در [CONTRIBUTING.md](CONTRIBUTING.md) است.

## مشارکت

اصلاح‌ها و افزودن واژه‌ها خوش‌آمدند. از [CONTRIBUTING.md](CONTRIBUTING.md)
شروع کنید. برای اصلاح‌های کوچک از قالب‌های Issue استفاده کنید.

## اعتبارها و مجوز

- **محتوا** متعلق به نویسندگان اصلی واژه‌نامه‌ها است. این پروژه فقط ابزارها،
  CSS، پاک‌سازی و ساختار را مالک است. [CREDITS.md](CREDITS.md).
- ابزارها و مستندات: MIT، © ۲۰۲۶ علی احسان‌فر — [LICENSE](LICENSE).
- مجوز پروژهٔ بالادست: [LICENSE-upstream](LICENSE-upstream).

</div>
