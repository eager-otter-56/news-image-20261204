#!/usr/bin/env python3
"""news-image-20261204 v1 — "The World in One Day — Friday 4 December 2026".

Python 3.13 stdlib only (base64, math, os, struct, sys, zlib). No PIL,
no network. Writes $MAKEFUN_OUTPUT_DIR/entry.png (1024x1024, mode
0644), deterministic: two runs are byte-identical.

Design: NI29 v6 carrier-split broadsheet — navy masthead, red strap,
five-stat numbers band, region strip + UTC timeline, three heroes,
twelve cards, ALSO ticker, schematic world map, DATE CHECK box.
Every story carries the same solid-colour status chip
(CONFIRMED/OFFICIAL/REPORTED/CLAIM) plus its source; a UTC time only
where the research record verifies one. Stated counts are audited
programmatically (see build()). Nothing is set below 10px cap height.
Real Liberation glyphs, baked at the exact cap heights used by the
build-time baker (bake_atlas.py, PIL) and blitted 1:1 — no runtime
scaling, no hand-drawn font.
"""
import base64
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024
ISSUES = []
CLIP = None  # (x, y, w, h) or None; honoured by fill() and put()

# ---------------------------------------------------------------- colours
CREAM = (245, 238, 222)
NAVY = (18, 40, 75)
NAVY2 = (26, 56, 104)
RED = (178, 34, 34)
WHITE = (255, 255, 255)
INK = (22, 22, 22)
GREY = (96, 96, 96)
LGREY = (210, 210, 210)
CHARCOAL = (34, 34, 38)
EDGE = (70, 70, 70)
GREEN = (27, 120, 55)
BLUE = (30, 90, 168)
AMBER = (176, 124, 0)

CHIP_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE,
             "REPORTED": AMBER, "CLAIM": RED}
REGION_FILL = {"N AMER": (30, 90, 168), "EUROPE": (120, 60, 160),
               "E ASIA": (178, 34, 34), "S ASIA": (205, 105, 30),
               "MID EAST": (0, 128, 128), "AFRICA": (34, 139, 34),
               "LAT AM": (176, 140, 0), "OCEANIA": (0, 120, 160)}

# ---------------------------------------------------------------- atlas
ATLAS_B64 = (
    "eNrlvWtwHNd1LrobDUwPgME0+BRIDqdJ6m1TFCjK1FAcTpOSrIctv992bIGCTMk2JQ0tWxyZo+mGYQtKSibyqlPKsUImN/fH/XFvlXxyrkupKGJPRuE4uQyRn3KFIXvOnCvkh4toBLeMZtjsfb+1ds8AoChb9rFTp+oAmOnu3fux9tprr9dee6N/v/iMOXpn79rt9wjh+AJfEt+WlK4wpIyEkFIG9CxdXVKCg28Pr2RMr2RgSt+RmgzxZ0lhykmUd0I7RvGG9IQdOZHQZZNuYyfE7SyqtuhWk3N8K+mWGkQrv/Q24Fvxy27fS2UKhi44BBkDSfAq0O2Ie4EORVaMvk2gduqmi57K2KDOEx4IJb7CDiNKY5yZ9ErYwBY1GAhUBXQKA4k770yte/9+4DZkhAvKBqyblMEg2FQBrsChChhsakxQM4BHAkpTTlNbdWS1A0J4aCBrRLVaKCF0jJgv9gN4QXW7AtUG1FZMYCBrAoBFAFBW8T9lVqK1X+nnjjv1tbcdQF0hI1bhNEwomZDoMeXybdQhYkqmL4xqaMrQloCqgfyOtAjJl1CBIWcAGBOIJhcALhFEArKCnjui+mRy9xzVU58B4WzcKeqfLhV4Ht1GK295Dho0+stvCXBFIytvXboNr75lGIIOfRlX3ybgKPQzuhXmf72fcNedPWtvBwuxmcQZkA7lM6Lo2+YBkJ3JIn0eWd9i3Dv8h37aQGqIb4NLECk4scVoJkTLkOdvYAQJyhUZMcVgGosOCWncs86ocP9ieqZkQ6rJRslWMgpuB9WCs2jM+nSZEI/qlKo34iGOugOtJd9Btz0FEr5L3ErEqIh4JhMVXmEWtYBvAxyHkNPkrk4TcmKTyC9inATWEn5cmzkNfYfMZHzFapIGDKnIDfXfeae27o793G2vO9p6AjzTp8MvbH5hJX1T1EAvFOtBJkWTkjPRCyOmF7o8FVGmGXrhtOmFHdILi7glMpmSMk3y2Hv0wvHphR3SCyvS8QIsUNL4uTbNJI9eOD69sEN6YUVERgYxXMqEFxpN2YDkE17YxAkpE14QM5WBTtMyokx4gUx4Yf+ahMxTgwfXZFzpjCvB6f8jLz5wp75uxwGeXj7D5jKz4XkQvkuyGv6EnBVhLaPy8NdJtn0kT9H8ih18c4/1JQ6oYGA+KDk55uQItII/0J8l2yRtSPAo3qZmgmJriu4VD0yg/sXJNaEEm2B61qWSdCe5bofG/hKTfIMRYi7hRI0ui13VB5a4USIbdZlMdT8Zht2QBzvuIeJTRM7UzVSaCOiI2ZQSsIGS5hq3YybtTMhYaTjg6pjjLJRI7Foxda6YIDlhOV6XFOx3ICEZDF3SYDjSpcGANhHTPHMuoTHSiRKsh9zLgAejzRxymtUvUhVkJKmKyyyVFBM5KYWSTQJoC1ixwUyTF1gromSnw3g8lmQEDQli5qi6bHElU3hJ7BYIJY3CZI5M6h2JRcWuFU4sRpidKCOETbmkemkdHkoESMNw152967bv/zWnpEgqUdhT+LXDLoEzehnfiuztqJvLCbuiQTG7uMujEzm1MpeWsMSlXEuKypJiskxn0d5R7VUFlik5K8qubExbLpG7CtKyGt9xu0yvWLotJHTuqDbUJFBKseSRiROVhyfOsmkP0gLfIbHrxKS30IQnSJi6GixqCGRI4Fh0VKE2J7N4jmxKXp6bus3mAE0WIhamITVXPQWJzvSiANR4rtqSCbFDV4HWMS8sTBViPZPMepRG0KVzpbUrXVsxE4dqU4RoXCvZU4o0qkoqUXNIsTVMfHQeTQaEJOCky44DJn/XYAyanXoiFvFeMi57OiPQFa1KkehaHSt4jL6Cx0jiMUr7hGIEfousdRb2U6QesA4kw0T3DHgKEwREFHbETPQyM785VgpOUXK8LFlhiZiEoxTYpWG0qSpABy0IqgfTwjzPvMlEIU4Y7xWWD7Osi1jEFgJQGg0sqvDVZLTjruxbzgi7bJ/EzwRbWSZ3hzmpBxTZ"
    "iQlpUEtK5UmUnSV2nBCHsUzvMWXXbiJVQYgbP9Wz9iP3CIumgOCJwZMhSLQ7TZUkxY9JgtVqN7EPzCihEuF4qG0KEBqkuQT8gojHJeWCKCqkimwy0TyT5A6bdXhJDdk+s3dig8IMuSF88JKaJfnBDSE/pZL6BLXPM5hWXFULZbADndV/dN21We9Cqs7aGFVGDXFlGtsSVJkZUp2ozAWKYde4ZmRCkQy5TqdB0h2y3gB5I4drBU6LBhdENxkTfVI37XnIAQ+fhqTGaPogn2/R6LfkFCoCq4jNkCqiSYuGXAtjFqOpkHABVuIBKjCawIgUOKwABkKBSV1kvdLnLnK3uIs0RglmNKpToSFU+KIxSipTxSi/4yWV4YM/2+cxYuQTPlQtlIwi0uMxcnzKbwXJSDIxEJTUEEQKzVolvaQiBkUWNEbKH6JMs1A5Sli86XGXZzO1IccNd2rmHQ/jvUqs8relXrNmuPxFxwBLfC6KWSW6veIyiuMk3FC5XGgCNi+QeTARyAjzp4o7TBqwIIy254TQhQPizaLKPhhLkCJueAVMO439EG6Vp6PF4sPg/rV4MGSVLaBE6Ve2Es1j2YVNyXhmnx2lTRk4Cea4/sRypZKWw0kNSiKoMHJV5pUWyynDA18raxj7RgSUsGohbHAaA8TkhPQCGkyVtRkqQR20oS5RVeCLVeKR0rKIXxJzYFxFmuzyD+W1IpHBHUm648glk/e9DdSyFzs2ph4Yyl5bV4nev7s3v2OUJzVPUB5jtgG4rd9G8q9r6rBz7z8CQJV8m9V713WDv8yPsL2n+MiWVVRm6/rU8OBtcuaStGcjeXIhcqbnY6sROmYrsqf8yJoMSoYXWjqIQPOLagJWreYVeYpquiSterDtRmP4umEwOGlcioyF0JwNrBnfPuk5lhuXRFjVglBvBUbDN6c8y3BzWVG4fps2vGU7xrsi8iIUpRWfQBRBFdUVHx8E7YuK7l9TecW805Y+ruabrr7sc60ymBMgtLww3JIwV3yKwgQ5Wis+FXxCccO2nsH8bhQRgFogUWi+UEYysYtYvzIbWs0pv5Y3JsNK3qz7FcdwW1FenwoqWasOLX7K1WI0GqHCKz67RJTIZe+AyTp/zO40h6VywBLVIVMBQvxkJPJgrBXb03yUgIzPG1JUrEjznUA9zrkV+w3NjyJjaiHK29PRcySKPIuVQa8Lc9KFG+81zA/s0COehsQpLOXKQNMWNBnXCGr0YOtQCDw9RBqQ4cU0Q2M9wFAZgeVhXGw3xoMWGQHqMX3bxUR2NDBIoYcmBgCFaqhHxEaABz2wiTdaExHN9Njy8KCHkc5Khl9iw0H3DUDkWmxuEB8iLqdFDl6GVp30CDc28So0fIc4hqOFxPPQGnE7D2klgAhV1ycQ8UAgagGBiE4SiNRjDezf5X5BZ0S/AJyDDFWAY1MnzXZInAnDRMBJ6rHQYnFTodfcuUPJJQJZdFxcVouSLN8hFyG1i2+TOHNo4LUeMaZjjRUiwSayS1lt36buBfRtRJZPstVi6Xeyu1hAniaHdEcQGsQ1BJZH9ohkV6SDdJCNZy1AIPtmAAMS33aI1qHponXoGQ18CzkfAWo7ikhtIkkHzk0KBzktbZKIJLghukzSpNnxA/HAVixxGpu1JGjuZqwlxs1JdqYYJCdjsrtYSt+8pm+4fxgvZ2YXLkVRyTKnGq0gKNyyXs+uAhNxNRCwHnR/Qz0EsUTAC2HFcW3Phu4F7SYEytAUwHRUEvXk6gQuhkJ4pAJ4pBpMnyoVjrBcwwdx1HCje9CNh29d3wMoXFEmn8LSSy6AsoRGP6kI/fUIn8Z7AEOPE0CQxIUYfqoHv2LptyIKYliI923Th3Mb0BhoDfh1NS1MF6yJRj0sOqY5G87HcoaFjsW8xaOcvCYip2OkztiLyIKcbRRAuTqKoxauDDnff5O+fosldLKZfrXPNfnrr1HP9lXazqG14L1m5CzIkxGMIBMTLTZ8G9NZDxzDL2quuG19"
    "z62rUyu9gztW6XcMDlrGvHRUitMMquL2NcJcu4MYVR6zGjNRJ24ERlahaUuz+upXnnqFqU2vLGJ8JXpfpFdcNPwlRcHMhBjdppu5HYRVdpWCpjC6vtRiI8RMn8SkBr02Mf4Y+Fl1maO5gbEKtf+Bi724os62aqiumgX3C4z5mNczyECPxM5tqeGR7UQDYCk0r4lXgGLY1HTnpTtBUuS39QeYl5aGCGG3MY+i5sH07QDK5RSsuIpwmrAycJl19bhMPIe46NKFWY7POj64EpkMZD8ExHU5F6WrBFKIYS6A35DSrKYRpJXpCRIFNjipL8S7eqB3AcbNOwzWXD2aYrEJHd0Ki8Kpw7oxYeoByAZe59i4VA51AoHZYZKSQBnxMgD7CzweEbLTjTixf5VZZC7dculQZb6I+srCuozi51ERZFITbNd2YQnKyGTDxBd3Km1JkMAjuWAnH7KQpPpobCYAcRfUxzwFbo48eXxK+FTxqeAT2r4W4OPDhsMHer5vgHWaxD5RZx6fIj5VfJxf6C60/V/2+QA43ObbbPbvUFeoQl05OTwyiiH4ikobMZUyRZyD9KpA6SedlzYpQTShAktLbExSde2ObdkdFVMZjYziRWDlNWFcgWSbQwrUrQWYsieQBzJqKrRCBVfAXpPd23rM/A5Fe4RxSIE6MW7i/BDQeVBdAXLRdzx9IhZZM+y2npi6NLIaezIccpuTb78hiVMbkix+UNhlSIY5yN9TsLUcz7wCcbuIxwudR9degPSYQTcxGCEEWAvShXgL1JeA5rvdiHj9mjyRYEV3besdzm2/1tCQdJgD9kCNM0ArSOE41CSfbCuytaDBkC5TVWYWeXdcnjB4rQfdeZNMJOpdIlPUVHMUEcZMhzwF1cRz1GsaBDVXCwqldsDOIVsGpNFAJfEcF5aCJkliguTAlpxZPJ4MjdjxrUt4bC+9DSBMJ6Qeoyw5Bl2DPXXkpyIcdasKdKDdvASUziYYZocfq9Fq6WXp7UkA0q3ZICOWPISk7Ig9Ccg+68BQupDTo5xgoKSHkHrheFYbIzmDgja0AhpY8OC5kJuN0Q7G2Z5L2mGg1MA2QQmge1pyJPeea7U7DhFf+cbiZXSUhb5YwBtod5OuHmWB6yIyoZtQS33W9CR7XMTd6/tyg1stA+YbDf1lSMqwKlb+GPXYmVGEcQG2ndi7Xs9lb9UhSaQRWyG7nEj1LIp3/GC+mbEdQnTPSCtCJremhYZX0kLTi0xo6p4o3qSvs7Yibw8+OdLOBVPC8inpKXeecvwYar52+CCpv6wUK7ch27OEE3ZDhcrZo/NL5URUzjyfOT6RrjCo7X036Zut1deYDL74hT/WNez1EvfIVcxHZ+VddJyJDLa2Aoxrwil4BunR1b1ehhKWJkGXhTFbV2xQsI93W6+5EfKJiBi0PBlYIQgZ0mlGmJc9PaYQGXIEJ45REiVB98FlL2lIz2bMSj3bC0TkmMdkgfk8UCVGn+Ytw4iuprVyvFoUmcNzgyoP+Q3K7C/pZuHu7sJrsghoShVo4xvKvKG/RBsljgK2YXpMG7bLeK2R8yckVkIXrinS2KMc6ezaiHUevZrBa801k+0PumD+1CwS3HQxfPAMaO8upqUNbiVFzQYm+VIDvmu1zoX081qNzQy6YLSq6hLV2DLDBUxfhDEr7WFMZpMW0CXUfL7ofo0uhocLWJRbMyLYVwLF7TCPCzBQocscrXNovHYASMjFDViUmq/ITl1MhXhTEamhLtz3YWbJMBTYVAyZ7xI2yAbweOKoGJMkQkKROa+QHRjVzNtv63iHONZMrdjpSaCC21kaU0th4iivjc2xi3WGl994BTfPzv0iVxOQz1bzqTLd46UAIgmR54lQ4BUBsGfKQkNvuCbxNl4IzvMcr/BKYqDIXbKa1IlX8dixRto2VUNvqJ/4hgKAakz2rpT4u8ILksRaQkKFE5COIH2LFy7JLpd1Dj2bTSKPaLnav+c2bfh927lRu7MapBboyOUt"
    "lTsdgGm8xOCwdzxmfzhZupId6KFymXMJXkagnOQBt0L1ABEfq8Uxtdjdbc6lYt060QZZz6FJYRe8euHRQnDAE40S5bsnutQp8vDzOolFIFmR2YkdiNSazb2junnLDrVYaSQBhTEthLPxXqPhyhN/yNMwZYnrZC3+wuhkbf4Kki+1uLbsy+98yV/lSxVbWRVVb1Br6osaNwkW9cULBaziEbgWVeOotXwrQXDAfOe+UW14+/ar4p4UNQmdl0Fp+cRTuCcNkoZBjaqtIgM8RrFinsTeYr71u7e8oGKo24D1mPd2u6yYf1W9S61xw2rRiQdTkRZTFcOrK5d6oHfXI7ibrvggCPpW1vsipxs6wn53qkuHBYNpSJgMCJMVarBImMyyvaIGhAeY57eZxEpmCQCD18ZcInSP1osYp0E3KjJSSw4E4cqMwqcayytrVKLSmKDlGyJezaOmCQsiYJ5AGYuUMa8nXg6pfMoXWG7ff6s2fOOSfjvTWSNlRFOtRVTAPImppYI6dZo5WaqyTM0wd2JwmHEli3plWgakda4izXpaFDOV5HKYJXD0jQzekcmgmgoralK6Cnf1XZpLYkrJxYv0B+7Uzdt3JGzXUHSsomI8i+W0QTRL/J/QxStsGnEX4I9aU2PHwyhyXH2B21YBNypWQ00wtSbA8BAnpUF5t4xKPHjJypIDBZKAmo05xIxmYkSFYCyRHCfU0yInL8iqlT1ljrFtrBQZnrTJuq3GeghHlRHzMtX6kFrHcpOojQfv1Ibv2K7sQxUOtcCKO68Gq2VJZrnJkmSyePkbftGNmIzUMo9aEvwPapyXvtlQmekEhdEy20Mbe4bXK/onjHRWtLmS3+KtmmlSfohtd6EW+zxyMV+lrzpLKrz0fgsvC0JOeFCvkFKBAQg7DOqGiGgdnNyhtFLLlCs+3KEgITnAy6aACnZhR6SEM4K5JYtVWpOHgFVK1qgglgOGQCn5VZ66JZ5ENs9si6e1ycEnBscDNHhtfV7NdxWt6ajI4SQgl0wCjg1REfmgfZ7sgcUzykgmDfff4vHXFWFweDwHK3EAHEsEpcSzgKAk0g14tEweNk0yn3Aikxey55LAH1Y/Hk4kRZwE4qn4jXcRAAnHUkxDRVb9h2U0OJiAJYXHrI8yMrMJKWO1Kylq15QUH7G14eJ2XnG2ZSei2FYL0J7NqhBjU/D05phxjiXgR1IYPf0ChCaM9n14LNEjzCg8FlFHFY8zYM3QjIsAq4LHJjA/HbFqHOCxgREz6RFGAh6hg5boEQKeHtEhgr9IzkV6BDXTI7iry48BMbqiLi0WpvYlEt2Q12/wo8X6Z5EgpUeTlc0i0QQ9KhIvEiunRzWPi8lM9rRYPVq+EtOReiTriR5DVkZIyHGQY1kxQZ0w+FFoVju2J8FsJPQX2FfJXmafEGmSY5lW1CSZJqQS+OQVR7JDC2T7kCUUC2jGB65gmJkmLQ4WobRBfYcq5wMrAZI1it0uohtINiUlW0CLCQlVok4HSNZk26euzSDZkCUOAiUbwAbd05oVkgmAIod4kAZGySYnW5ScWAyczKKebPQim/QUTE3JMEeJGmocxh8S3ej+xyCqd+y4KsaP3blGnAQQmYxQNrOZxfjKrGexOMEOHVZnIyJj8AriAk2Ohj1JyTGROHm7UGaOvQanuiHzrDGoqCltWST9iuQLlLy8ktlldXOTATfZ4GTliWZvi6+ED7vWlXxWyqfOgT9KihudVt3Edvw4dLGbtiuRmOikLC85Psknoe+xxkoLhmwWsSnFRhUtUjJlsoxZnsTWjcqFgqwlk2nEdVmx6DTkmipUMVZMhHkKcw47EL9yEi2kGknkjys+QaNc+F9+lL1uELEKnFZOHeed+y2UkyfqbnlRWx/M8JNgGKPKxhZLUUteN/i0I9fYOWWyBWEs+37vf4a8uqyqTdXshMvCXVXMlJuEvupsmdG3y8ahEsD+0rfDcNrh0vdyaM1lrbNhJpRlSaH+NBMih/U3h6M2"
    "PnVjL3uRObCMV79CI7RdowVWOhWIPPSJCvDcRivTPoxtVxRULJ1ayYiYoWnLAkJsZd8JZQiyR1uogHCXWTDv+1CuY7UQtGzpyWcdyZhDjteFiMDHFzCZpmklkR3RMTuEPg1N4f3br73QQ84cm5R4nfeEOBAY5OKXvhbxFhJaZ9TJvIZlxWaGtjx0fCmqvBs7qkyP/+isWmebFBOnLz4z2jO8/bZOLBuGyaFlBdI8lBMrL/5nv5XkimWTnxBQJVyYUP4omgEC0EmCbPVOAK+b7H5kRH2WRPxtnV0FriYXOXJ6ktBFvixheIS/PGcOeb5wKyZjuErI1Xx6aboab81QzjuTA4NAeHluhkNIdJprJHjxkmJ+Im3Jd0dLDnhJ6rKKj4zyDGCFtWxm2tM8qrSkQeFSeLnoXnM7zNL+m+URcRxLyq51XsASQrmZlXuZWvzcvdrw/tuSDUmdjUlSbd0yY2U2a4HqtMYelWqC+xpFFklaCdNZBVdXoIMCpZKrWhmnKwfsuOpqkuMEYNPVp6vgKzkyHd9U18B0/Ly6Bnk2HeygRESdJ+WINCQ7LBLCSlbIWIW+ydcqLbED9Ar+6Brij69GzDGjgaFiRwNdXX1dGTCs2NFVU1dPxV0p2515yvIrrzC4ysvfuTJ+a2oRo3stJSGdRb5+HmR323aHjP02LwfTSis1TYEYRL9uh2xc5f6l0KvQ4D1upLRJnX3fbJ21Gcz8EmEsbfFItgUtEYNiAypafdmmrWTvCBXZxyoC+T1EiQqS7k5+UsmxZxHH0ZJRkkyCiCPkOuRfYcJ3qcUqtWjQ+r/GltgptaWQlhmDLyR6dawlQbQLzOR54Z735ZFeTQQGYqbZxbEpgK5I3ddUVBZjhQiAQutoGhFuyPmtkxaNLGoaWdx/dlEt8LBd6Abpm0vbZBUCRLI64Hb9RHb4m0o2E/VGJmsVX7xNhyJpdzZc0RI57ziLSlQDdXGSNoTzjChSh2krok7zJKvGjHUTtVf3XZ6C5Mn69Z5y9BSQEtEkpynxlQJFY7dJqp4k9kvLF5cJ8LmOHRp/aX1f1rwrWX03A8vnVW4t1iMj/M09KlevdH+H46A4MilU4U8Gs2AKctR8FcvE78zkXVW9033wZY6DIlbtqsLVpLB/deFrVPzl9T2dbob2b6uXYRJo7X7l5t5hyxK6q5Z5OYpecOQBrUIaUGdMcLgSuZIxPvMYsTpM00l0kiK4ALmKA6ZoUPQojz6U0CMOLEaGCiGAekt8HapYC5Ow6XHEhPEGtfjINnHg+r5rqkTx2Hp9KDsAcanHBL7pWa4NRJUPbuvJWVtp5qog3lg4EBkQG5pngIzNyAATyihljV1PzFBZwSSmEJFKbgO1MDAo+qOBRKhqkuwRWvahLSKwjihkok2vwTqmMH1Ig5mCBJ+S05JWnB+9UctuvZ33BIeKuq+9fv6uC+x1wD7L24Noz2xM1tok+HSdlihov4fjUXAG4ILpNh3C4oEa2IZlMU87cWi3iONRjIUmaZsMMjhJBkCOVim2NKkhsgI9hoUSUwwn9HJCQqx2dIF9jOd7chu3spJJ0aWRFdpmqKMuVFNEM2gBBtLRiCF3Vqx/L3/AG7J5Isa12qjCBXxiVHV2tkYUAwtcPHajDswpvkiOI1MuC0qgEaORs64VDaAyaBT1oXTKiDbmUNQthZgQ9hoghlYHg+TIoXXyq7DodJAUkmvH8ZIMIZEBhZB0avAwBjC7iS6IK7C943BglU2L2+KrCnM2BwtBsbUbkeVLI7TamF+gGtDXhcBajIwr6mEZbb8L5hS+wmR/DzCnNRTmaL8+Shxarw2tv53cKrSXEDXqMmeGZcerSx0VWO90NNsk/mak/I14rek0A9B/LB7f1rPB2glCTicRZcDfSYrIEjwkMI8DK7B925ccYOVgVORURPFGHN4TceyVR0RKWVCrhl+OEiKby6VlRSNhRjXFiHSlXgeW2kocJZ/QUc+0wRGqij0D2julKItVbdSz"
    "CFZMcUTTavWDA5xIDj1xY092245kmVPpLrw5KlBzVXsPCRT3TFuSFpR9w/sxncBB302aa3SghuOjn0CH8RtNaNGGZkk73TAcwdfW9AwN3254pk9oJ98EXU3fWB5wgi5LBu1X/XUo0E1+fb0YWr2PAg0oZlvy6qqpYsAN96pYnyYairp5/kdvQDqv2j+zFoyoHdOG2UnpYQC/Ae6L0QsVB1GKidpkp7YLvNcEmyJLZBJkTpGZ0A6hCusUFEMmk+1D7YQqDLpFkSnM2zYk/iWYITHHPwQsf0zemnUyICoXRNK8qzCmjQATRONE79QVnUPZfdoqSkexXCBUHV6jZVftoH1u5nuJff/VEwxea4qeLPTkdm0RHIpvxVZE8maGToWxaTOsVNvMfMjF2GKOSi5El7dL8nDQOLhMiQHtj6R2iBIxRtQ5RZq0NY8CXIlWf9NFCGcm9MBpsmnkPDmDnrqxJ7eNeuTR4UamZPbELAKdI40fSutvY/Z1EyxJMUgtyXzo6W16LreVnZhkd6IjpHFx3LrTjVv/NQLWKXCVY9NtDwKGtq1AhzMDg1UflzhS+UYtt3UHb3K5xMPJKuyE9PELzJEMswla1GgmAg6KDSk40COgIjgUgQnxSHE2kIAOMtjIQEGjy2QoRZZyDRrtnSUnBgUC8VIqiTaPwy0X4ncT2u+U6ibHlITqLJojN+qbSCcQOWgitcQRR1t7FX3wFl+vq9HE1nJw35NepPqjOsw1hCRxuB+0y5fDRekAAeB7Fvkbv4oup3OsFUnz+JvQCTZtYRc37yk+BdTL6RgiohETlUybcqIl3RxAmFLxf6iU6lJR+JqK+DZ+6Su1ek9E8MzGntz6rbw1AGqW6QF786E24xm2m4nFrojK0lE0EW/Ij/k8HohMn88oItmHVqxAbenWefhqoXY5tGZIvpAr7FvrtfXrbiZbxSN3DAUWklMSIh+SYVGS2sUbtXnfstomTiPwyxNd9vnTlajWlbQt6Ns3apu3bYGOFdsxnSfikrPQhEgDH4sTbvobTZBCzRQ7ObpmQkaABvyE4gif3SY2b9nCZybQBwA6FOJPWwMDjoWhGBuwWQoFUh8j1ml1hgQIJAL5ougzLegj5FlB2w+Ecy5RfpUGrnbVBwl9BSpSkcIUDbXF5+io2Lxzy5KNL/gcFKZRg4J0yBXm8ToguL4eaOD8GCDwU1hxAXPUCu0R94q8pELbDiiMEv2PYO5Hm6UJKsvKKRDVtN0AR2laC5BzC9OXMD8vNyLQ3JU6b5X2ydIhGUE+ERWxQuRIfJonhWRdTZmP5KeyOfTS4n6YsBJFBfjcajlgIHQQDh3IAsDI0wq9IshTGIygNVoo+LSUow4UUUcwuclM9JfxEKnckgZvx4DSDL5Fy8QKF+BXkCo6BoRifGAmgFQNPgYifm6btnnLbd1RBZowmsVkRPmD6mnBmExKVQFXQs5Z3QP7czXGVhMwzShAnYsqHNBORlUhR3ELMxlVimqgUdX9ZRu4XLUHA58xU4gxKBljeSHKJXyqyrJ0EjOWHIDfyWubc5bNLh1SfycxFgUA5TpBAVSHsRllu4u9w0kwDJ8qldhjSTpFaBhA35jjp5AOKUGxiW3pZiEGZqWoOex2IcXPP7axJ7vuLjY5PAqvpK44PIN57Zse9IiXvzmw6h2JZqiyQ0CEvBmSt/FwjvdSXCUmV8HrQlTer5p92d7iL95//fxGHaDzGhZIFtWpat9jm2yqqrZjDu8mryQfumAzI/vlxZcjyvJNOrmCzJja9dqWbUPgowaIVYMqL0LM7ZIN/J6cCvVZT04s+GYQAV0xrf5Pg5E0KAAwIPLZKK5/ZMsg7ykf0vtTG6V84/Ic/k48N3sClhjd+9tW6/2Z/ktQSKEoqL/g+nVa/5qN+oRXLmSzWt0bLWQNzWvTctqcjAo5Qxe+n8PF9csU8nFZylyWspeRnUsZ4oZ1WmqNJcZEBtggTTyU8uQPF9t2OH4yo8+79igdz0EHN9oU"
    "CjsUadPuzsWUFTTiEblgO1B3Q4c0+pQQnhgRN27T+q2Npgv69SgOtag33Yppan7eNNxi3hSVYlEEFXC0+dlGffbU7NQJOWfua8/kFxoXLs0YJ2dPmOaJYl4UK8gXVPS6HxiTdT+vN9yKMU3zV4fSACbp3bSpp39ko4jUCqNrND1j0jPxN+UZU65xktbbMDgYM8sftYNiLaiGYSWshkExCOwgtPzQ9KFjOoQwaUWOEeRv7u/p7+tXjrpbhnqMwRt0PywZ9aBmTiSf+tK2/gncooaJwKYnL8SdpQW3DgmUi0w3xEPyxqL492WlvNCmR8PHx1MNiPeZot/MQtaIbE/u5r8iDX8aEO7zL7fb7eZEr3j/+p7MmrUa78KkRaM88RvYMktb9YJu0lKu7YP65r4MmQuze//Uu22o57p+5ZwLd9Ab2kAa3T4IkDfrfsVkAP0iA+kyoHk9gVvBXjTdUdDd6o061KoJWKCRbZ2cnPWeD6yqcUFb9EiMQFNfXErBTcmcbrbIhjRJgu1c10MVQKSRkwAl8tWU1UMHEPCJAe920z38MbhjBQSxY12Y5GZIbAa8KdmBtLJgPhuBHvIeCd6nvLSHUU0dWqBzoDw1W1FondIW/ZJqqkaWI63bgkvzypz0+WTAamSdJEOFDowSd6KOtRshEWkRl1d21Rkx+wLjpLgUmJbWCkqWXg8qljERBNbS2ZWBlmycpa8PMCg2Wf2knjUoBMgiiVIFbbYoMm92PgpND72wKRn2W6wvAhR7Gq9D4kFiN9ehEUMnq6kRhFXrpIaqqsI8ObEYPQ+z8EpsnZpY9O2qMedeCaw39Fm/WrOm+EwWcFNxFwZl1calcwZDQYsyVfb+lujAVlplcQ3P8HVfIySH/NIivHqisIRQ6kXTj4AqbcEvVY2ZehiWTFL7KO6+HdRAFS5supi2piwhVLp7ltXBgxImgxKhwGWAbCy2YnJ9hfINY5Yisaw8eGsY2aR2BExadw/1Dvetkcn2DszreC+lbFie8syfnvWLmEur1wmxX5TpRFraATHJBhAwkeVIYg52d8mm8DC2EW332b9vfY+5Orvi5LfuzxJxlbhuVxSgK4GGWOPmIHpImQDWkI0b2HCw4qB4ecjj0r4l+7oe6j2mhM+D7l8Jee8DiLqzz55vqrQbv7s5iwi2SzBi/409/Vu3qJAIjtWhMAOHMxVBakUhCkWjcSJnXp7KgUyOm1P+RVMLjhqivHfSLViTbs6se3nD97N6uWzorxWMiXM5vX42q7faU1Pzrbo85fvOtF+wdI9WEA212WsE4MVCnZShQlEPbNL6N2wkxdFm3zFEtAm+9AbUOmh1rt72tXlMg4oIS6Jq0apDSadTzSzy6FG4uuEbDV9vBdp8SNEXJUjiGvB5D5j+dRt5AyoUpiaowbMuuNYpYddELRKXQn2BkslctqS0KVkdyelw5AWZ8XQQAEWc8Cli7r1KipAI8U1qP7QnIoc2PZX4mM+RkHcRvfMPryKRR/XIbNcjBjzkQFNxnwKSnJ86ufPktOecdO1TCTTOEjS805tVEU4GZ1j0jTnqkrTJHxKw9SI+uKGnf/1G2qVIStwpGUdEorSti+DQ+dRgm3pEnuFlqSsydOnz/ut0UNqyQBUtWEFHpD5coWYWl5GWuSKXeCDf079xI9mxHFsDuzO0PQmOO+trlwMxqra7dfbL6ZzJpeMvZHdj3POoyBHWTAArnszXUOetJ+LBTdRZinDj4WLUrLxd7nW/Zoal2+ChQb2/b+PVeqT3IfCaVRs5gI5jvjrMjDgc8bflCed15g/zVzAikUVW5IeZaCKiuCjSwkgPIlIEvMhyI1vAXI8icSXkTVKRQhAMEkFvefdnZARUBAUpY8z12A/zqLwLvn9hUveApegjW/T+TRvJeUnnBHKUJ6F1Thy74pvOG/ocxLOsmM7c5NyV4Hl5wrQX2rNxtSqb01Z4uS2tqtOaMyO7JScjcCgjNmFIkPMZBolf/SgPDJ2Bwluz"
    "fD5QBT3U49C87NvQcqcn45IZVu1WICfbsTkdWrZfle5lsPrQUAViPhYFNu3HEgpyGUfLKKjJFFSKVAhZZ0OmCizkBxXVDeK8BLYIQW8Gdp1jsjg0Awr7x5Ppok5lxcSI9MsBppUpO7B75ikgXb9M0iSmo2PlVdNl6VZ8ggDd+usDClK/ogCdXgYok7qWHLzA2zQ5LIJcQeKTTF582C4gg0YOIouYSpb/VZHIbwPySkmPaAtUqHdoKyEvldn+1AYNPEmT6jAcgNEI7GnPOukWbYbBYZNSkavDLInWwyhcI6DhmvWNGR8ahzr/Gdaz+PR1gjnxEl+hU39o4xnN/CrxSDrEyBfvNfkzzDU7fJCCWzhQW1JUh/1Lkhd8Y9Y3m4FjEoSBwWf8fXaDgAyC4HgDWpBrwj4giRLqQVULSiLEbDS8qu6XtNAmGVSCfjNFZgSEk5j3xfMBrZFDasHgI4kaM5IA8OduEP3XbwQfMCha7Epg+lZJi4Aix4siM7SmJ+YguPb51ZLxhjnVWmwE1VJYNaemoT7PQyfEjz7bnHGrwXOBecIsaQv1Wc8KSwE7sxyPvKJ0tCDbmNAZQnAcB7+f5yGk4dTCEB0x66GtBVV9HkLP1+eI6dFZgyHRE61gcvQUqH7atS23ak2QvWGbbskmggCxVb/QqTAEherzgdEIrEkfgjg02gEQYV5wIbHpjMiANs9a7i8bwi9ep/Wvgy4Lhj5N4otPhQmUimwRtVuuxtEVFHFHOhW5H2EBU0gY5VrGoL/E1pd6mFhpcr3LrSLC32FTJoTFSW+vebGWLl9mWy1R295DG+p8Zxl8ZT10/1WkknN0p2ecEM/5pilIzZ/wK3lYokUyffMVbc4F9oJH1omb1vZw4bEhzRhIRai0CBPr4Dotu3YdRpjCBjCUNehkjKKQrXFH4jEypz36qkeRDZXHWVyIbWsiePS6HmNN7h1yoR1UpXkKQ2BPzfq10LwgLvtWVZ9znw/MN2COlZA0cTmsOeB984tRzRbjgGHNOo2tITJBApDxSe2yr3RNModU3VDCbdskix8ammu7jzEA7xBItZK12JSXAIA550GLVY0aS3CE5il9MYgd2YxD5wJo7asMQMccm2r41dAk6yGfLLDH3TYwe4xmKyAAoFkeAiozOSOQ1jwZ24mJNU9W+DX/Hr+uJ7t6s9lsXlkgDadGqz0eLYhxYHfnBgapHVsXoExVnQtgG8Au2bLmhak2HSmLCfbEdbqxOkcH7tEpeSK5aQeX4hKQCtxG6CFZPHZI4fnXvvnaoG705Tr/vWSJjX4dFJy+wcIPLb2+y48t4zj8xrprgYExJ3t7qg14wlLVfEM1B/UUbCLkI8XafhjaJWNuAmL7cALG1cf8PLlNz+bXhZHRmA2d6VMLdE5GHNuty4EDphKhWjolDTWXKIIOnfJ/+WP0FAZgzToQ+cnWIhk5TGkERdcqXfSIZLWrkp6+TsuuW6eRRm5QZEAjqNnapdCccUtVqMyQ5k6IfFZJUKJXs42W+v8nMTGu8nU6hh1dl9SPGIYwo+SqYXdpBd46BeV3YS5E5pVIJZX/yK9IPlGHfK5yZnzT1LOD60LpQJlvKU/QVczGfWZdT3bVOgMdsOTM5ByrqeSI92nJtI6OkX5q01FpsUlrzp50vzWk9Q9uzGpexdRaPIazV1dcM0NptaJvUz/WRYZyvljvdgN81NQ0kCfNhvfsOoExiDA05kkoH0bbL2FKRZAY7MSqQWyCZMMAM9yqisudpSE6yQJjcDQvsrl1dA6RHlqBDREZ5sO9k3NTr5fCY43m1OvFyjON5ky+Wp2fbczkK8X52cnz2YrtywkODJR0/iCdTggdx/RqosIsIwKNXApty6zPA1i0bPsGCUuTkeUxuwGpW1N4b9Uw6qXn0Iu1myMQS6kKiGslKAVVy6gHoWW6QWhOi0vkv3nON87TYb3s642U3LJY2Ya8onMAIZZJRfzOGi07vM6J1S84JWSzBhUD5qtP0W0U"
    "31Yjf1Lyc8zUjKEboHHUYwtGg1fSAtOFEgLE0dkYvqRD3mI9MFe+oXNjqAx0F5quN7zL0VzPc+0UCliX6riZZXXAADFCoM4M0M7K2vVATqEMtNT12pq1Kds11L9X4H+QEa0RGx7Zkmb/dH9Pqpe8K4tHj5ahZ20b6kn1G+35EFLEOn69KVLmmtRIZnRkbNRrTMsL8gU8jPoH3YaJh5cKlI4HcYOp9WXX94i0BntKLvz9xZtfd/+dDhQxoFWlL14fTv/bMTkrjQBZxI0jWmr9mpJWj4xsoVBoee0p/XghW/AKs6K9Zz6aac8e8fY0RTNn5MqFI16raRi5gumjbzet1VKr1+gBNKm2Vyhnc/pxAep06cjC5mvPNXPzs0V7GpQckTAMouLNKS3Va6B75Vv6tb70RjOfKxYrlUq5HPBPuYyHYjGXN2/tF3gfVArFYj6fz2ZN/slm8UAlgvcNiNTgQFar77Hn4pJRP3fkb7e8f1jrzw4ZIifKmmcoDHeexPZ0z7retJR3PXVbvzZMb8MdlNQr5e1ptLUOlVPtOUBUBB4IqHIwamqpoTXmhLTC+VmjAhIxA2dSBa3tq8/k7RZY706zJ5VZY+pQj4OZdAA1Zfmf8qh264nm54ywqPn5jtDMa8AkS+FdnMlCpivI5BY1L2/6VTrty3CJoMEqjOBOpgIR6L4B+j8qLuqvZAu5crlVb0xOK39DQZSFr3kf4Or4iEPfEAXtghnJxaaXp/hTELDlzGM27FaAedKMqIO6lw/lonzDVh2cs+x5mG53cSalKfimKBsuMlIfUJWgMlRlQUFfV9CD3OfysE7xIHm+WABkKtizoouMz/CyvBCXCCbwJacVG/7d/fpAr9n5F0Z76WlN8rRwyC/SKGdFRgRWI3YaoSmKgkN4wJeKYnTfsDaYHUhCBvlH/R+NEhejzarE1UMjwJ0W2e3IdgMdmYa1VHaN6TttecGs2F4Zr2nuFgn5gk+QcfOiIvZv7Emtv45YoISJY7jZghipv/2s9dZbB9sNfTqXKY6NzruN04Y5kiuOtX50+mzj8sLUtEEHJAzndVrmsT1xABNn1Rp29EbiojgqjnkFP1fOF7NZw6BDu1ty3i8G+TJGBMN/z9oeZIdghkw/oc+IRfeYt8cvkr8ECdocHytq+Xnyu6GBe9W0DOnf8ARQUfTzYoYWLihi31Q3efGAVwxL9E8VoGjep+r3qbq8OaNR/ST8OmeNcoPP+1VuMBQfXN0DEoSIviwXXYpgLgIxVz/yEsj9wz3AanLaNGGcts+ueOKLeGDdEsQhIDaWIKYoUrBJ7bw46uVCi/4rl2e7DwLi4TWBufI3YdNXpT6UTrhq8vpDoMHMGiNwjKumKua2tORsZLkfZoTQEbWvw4KcNo1pfQZoJiXEJu3PnJpsePN+NbAqBsbnYe7m8h5dfVH0+JH1VG1ocrDVJPSMsQuvzZ07enHvwoZL56KLtaP2Jmt6utlsNYJWWPY/yp2kY51U0O4cfmenZqfazVazNesv4hfw4NfyrY/RQuOajooP47IaGK/TPwEg5gwDis5lKkLyavNB1SLtA0bsx9U4tsBXFie6Me82xnFWdsYx0Ggr8ieo9pFfXHspqd2WyqVfIe+1JGM5+qSir5D+ec15fQ7ktNfb7OcDixKs2DSmJtoeETzQ+brmf2q1hn4DksiJK6VyvoK6HNpqxCcE0zYXjIyFyRCZwaeHBSgn8c8ZHDEh6Ojsd735zDUpZ8WvFZW4cv+zq6nyQD+vzbrP+fmiaep1L6hU8nl9Ssx7wGdBO0tHHNPCQ4TKP7dBpDasgToIbfCcOTFjtGanyguN1yqtc4XKxVxx8UT+yIxRmNVfeWbi4l4vtnzb8K3JwKyHhh/RMeaf574HZiVfgaDDVwXTkNUdUGtAz8ViFRcC9AtJXspdyHVzI6/uXf37RfA3c40TY5qGipd1abOinqvJnP1Sf0+fQY6nbK5QbjWmli6OjH6HRSXkNAQ1hCREZS6X"
    "I/mcNb8MiU3lwpWFcMHIfIXYawY8HkpSIefzq/Ie7yK0qEdMsSmryWgMGoHRS0rAQVMbyJqWK6dknqBsQGoGC40Zs1iVV64sNLxHh3v6smu7M2xmGlwvPFaXekTnOOJihcdgZxTDcdQ0ZJp1ErsQQ4mkKuaDRQklWTw2DD1pbRcT1QVoURXH79YTm5XnMTmaM19V9UwAHn9O7QShekRSzyF0vX+tOd1sTzQlRQEY+oTnlwt04z4+jN6ss3IQq+etkMHj2ifPW04k5xfQ8r7WopyOTO8J9GtoLdVM+0OeW7hwQYaStA1H5wOKodeDKstfS/f09a6VHX4nv45B6dt47LzYN3fs/OLf8JdcFN8wl9dWOdY8UVxovs4i1yETYH526vV9fnBY1db9eXKkZ2C9udBauDAzJzEPLEzpOtSBiShvBBWr7jsrbr2nhnuAm/asfUqyqO/CyUD7T6P70Nx8O5DtNmyOzsaaff5Cuy0n6ST0MmrIrmvTWY5v5AOniyEjzoMXzZSWmKk4opBZ/AXI7OT+5kDPQL85uyilSREOQaWYx433DA8lqSmRvyhKGlrBnIH0lNIOHfGtfmH0r8bAUUxsUgaFHWva+zZ3dOVYkC44L+WpV0L/WVOgo0He3+Mv1NuTU9NmPlvIB/v8vdDSYhHCuDm6TgysNVtBzcLXxU3Z9mtze08881fNna8c3dw8cs4hW69k8peoMJxQNk8Uj9XPmcqiAEEeaU5X7An/OWptXZAP9vjz9XYDGga1Vt6M1mxMZTqhwsOshtJPfuPvZLWBjOnMxo4PHaQCS4wuBv/7geDYgOgb2Gg0oJ9nddcvZI3JdkCRFRX1qLuBbXpBFXSiLzmko+cHNBQL6VXO0LxyzqBAjcZ8UEkedapR1Ia1oWxfVYf6GkBlMsXaR7ak2NgxUB/vsTPDbagr3Tc7+/jjh67PiL6MmRl7M73/JWdRjkykd07Hsj28NTU6Lm7IaPrg6ozRip+9+C9v2ToGIbzr7erMP5+cDzOae+Na0bfKLGbs7IYXMqezz+i7tB++fuXUvp+6Z7yzY+3Rgy+Xo9HiTTTrTdN1tLOpwojnALEvPLv3lYt2oTI/LxfmvZv7tD69T8a3GFpval2u/cqRs4X2cfzljjSO5241BFJbzWyh1cwdwd/ZwmzOfx+xgHQuu+mR+fqPzt33/iGNzROvYKCLDbeM2+2pnlV6Sv7f7m2GNtSny3hHSlvVq8vg9hRqHM4deaHQfmlnM3fwhcJoBrg189bs3qlWWLPU1zMnW/5OvBg080Y9PJr2czrXWzBEC2z3Di5jW3P2lOYFhbxlTk14tBNmV/LiIr1oBVXdK1tT7Qvt4E5GNTR5w4uG6uf2NHJHTpOnSvNysB64lHMhBg3snbk8o3VK7eYXlgnY+IWC7UIruItfgKA4CsrnaKmAyKewBFnr3Ox8rLqEqvbwi5I1p7o548ygjYWTDf9uoyetZziedy/d0rEu1s+D4pBmDGbElqJ1crqOfvskTtzhfeSZSY6cpCMrSpzNzZOZXwN+KILG2y/sIcKdZV5qlmtE1MUsny9KaNy/Tutbs1qjYIJKNiPa5uHmv77V3Dg6fjpTmTSHx8dz/70WNk/kYAaMWjFm8wHQEAQCTPyxvRPnsn57Kldok6F1UQ8s17+HSYxOpzVezwZ763NQJ4K9ILUIfEPOQUVXNOjL5uQrRrDJzYqC8HXX1F4xKgXpx+I+VcOknDZRg62KWp6jR9lggYK4P2gSBLyFl7i7DiOqw+ppf/393FlSOsFIOFKbJz6pGA+s0vqIIzvz/oI7p72CpssQep7lgVNNzkpw5Ae59WCJv/LZX90n3XsopanJC3R/CGQ0aJotDEWnEbv52mzOMbwPJ/XU58xiZaFxHrf+5cmmCdUmOOaB0B5mMLuwdWtAtR9ZTWDSpkNftuPTV35wedPi0bdn/vHkD+1SrRAdCdvuR1X1kI91aVy0XqsdudRsn5yqbQ7Zr2V4H1vZ1Ui5"
    "jkx09Zg7OzlFwufjCo9N+XpHzJpyMVYikzRfqoHswpbffmcNTSBLg6mtgbt/sjPmc/rr9B82pH4qko3GtFnMqb5+iluyGvKVzR6UcejbdJ5raHqOcQqS59NDArDSgGZFTiQ2vO4aovsoPsNN+LYb078T6V6kfi5bqUgvEp81qQ6SQd4zJIMMI0fOgc0Y2d0sFXzxuXWibx2UCHuqca6Ua706OzRVvFiYfWZq7yt7XvLPPGu0A1r8qNISS158nmH290IKHelIIe8ipBA5Q1z/C+q1PXkOrPF81gcvJU+DlxVl3c2JLw4lHKEIRQgKEcQqGANY0peYs8pYsVX1Z0e/w3yw9cLIkWZmtH185GDzy8xr5bxitOoPyiQRzUBW9w9vboy0X96V8sPMIxmxflCT/hhq7tPbxw9mtPRgxjYXzu70c/LUYrZ97tji6+VHh7TewWFFZM9deN2ZIgdr6Jjty4vFcRQZyFjWrDXFUq917mhYfYwLMGkunL0S0X8fgr4eW7MX/mr2q50CYF/kd/FzKHAIIBvD+WprRp7tKMGPDwGYVcW5C02UrENktuJ9l0+UczADIls8sQKmN45OB0v/5+hrKa1XH5bs2Pk60NO77mj5qPq56H0js1Rw8+y+2ddQLjo2vWf29aPTh1VBpdGt1dKrMrMnjl54/dL5gpOzj1tNsz013whbUTkulJ8i8DKzf3p5tiK5VQag/DQnK35Ja6GGf3GPNN0ydwa5m4ARychtnzo2o2avOHLtriox5X+zX0sbGbycVqgRzzAKIZusF0IAb7bCo2H0LQOWhDlSnpWziR3RdL/NwHSBc8z5i8+j3mczIj2UAX2+kmtBPpeP6q9tpkXnvDi6SqRXZ+r1IKzu3vSD4+3xPzl3evzIW+dqdqIOVlA0kynPnthTDy03MLUQtZTnzOeQPrgKfW0W2iNHs/65TbSSCDFhQCMS3xnU0v0ZKet13/fJX2lDgeoXvf3roP4rrb9YLUHyJeo/mk/19PasUw6A5zlnWEvsg7zRaNWTnNa0WxvSBgZ7K9Zp6HdDYvUjW/pYTyJWO3Tlx/88Hm8jE6lv7sKpmn/9IJjuULo+8mjmgfj6zIEX5ZtjL+1MbblhUOiDw716S9799sP/ymvwJ//ovxyNbE1suXGV6BseKo4cGjk0enrL6bFD5w/95b6/1Hf27EztyuxK52/Kan2ZISBiz+SIpfnVp94+/bNiuylL5UQj+tktoKq+1XtfOfvMK6f3nD1y/Ih3K4iyb3U7N/7K7AhSzz4u3kejZ4xcf7n9g98T7x/UjP4BQsS0jKifYnufZkIL+rF7W0rL9PbIHfSsS/f2PlSU3XBmfAR/Z8dGB7W+/qGS/VpULWHAGvPhTNvfyYm50t5Vrjc2OpJJ6Rb0nm7OMhmksEqRuAvoGRiCkrJ5Smt4oSHCuzZLS9zJWIPsL6XqL4/nxjGQUUp4Ix/gOiB0cuasPK5rfjjX9ncnFb8cZVIwAkFJSLwryen5Y2Pl0cIIm3gFldMJo9reS1eadT+UC/6eJPG1sGpb8TFtIrzQ9u9OQZsZoP08e+luCHdX/s8iI0lMzlw4DoIpGe7+fYNaf39K/Y/RqMSv3Qr4TiFXiwJoMqQ3DdGsmVKEJkjhFvvXaH2rhvUwZaTE6T03jf/nLTOjD7x8/Zmdb4/85doXF14QoIGxMdM7gHEeHCL+OTT52tHM+HFn5vJkUE3dw+MvZ2L/Ysqfi+RFw68ZvhNL715+Y03G5ZruZwX/6eVnYsu7T5Uxo5bKzX8tFBYfJC49RHwRsx8cmBUtR8b3M/C0kcTlfzjAvNYXD5AoGYJdltvsPQXxMRXZvq2dyzutSDzIAPP/fKuRhDTUbfYhIssh9kt/iAfcbHRsES08uie2xYcZPL+WbZ0tzJl+bJbBJfyLkH8PMxiq8c4XueggYs0h2sTry7psLmkdx+1creB/lCEBC2pHzsxPL5+6azZywK/zH1PQTxD0NVIBI1poOpdzPGgY"
    "ChEnJf3HurpcjJTiLj5BZVZdo0w90qAQlkTwyawqeZn6jZJh+5W9U1BeP8U12tOXpwJHQCWzYFdNnmqHn4YmNkT4qHcksN8Rx+Izy3HI3Dza3LRbwWeHqIy/d+KVnN9+IVce11/e7B3Wx6jM51bDnhoib+Rb4ZnDj+9+5oeFf3z5qZ/t3m1ZxrTenKh7nx9i/L6dOdJ4bRN0Ay3YOwmLKOuVv8AwetXNYKOv7Ta8jgj4YqYzgXx/rFwu83T9EvOVeOdL4yOn6avp/Q6zgyYeX0DCS19mNhOe7uSwvK/Q9ErnNg0df3vXJmPykUGxdkCT3hhq6tVPjx4Enx4YKFlnC1nn1M/25uX58qMQlwNZHuw5e04ZVU351944sfSBkh1G5LdpOCfFY5yT6WjfhdjmnNMwTr6a5HyNdhJNNB1LHCKVJZtbyMiFzGgjM+o9TgItu6KUddyZdp+4RuP4Kn+tD3I6ywLe+zr6rK9Wwj78xmC3QPu1s+OvRvbxZ15qv1Y+rAqwOHlylZY2B+b2xZdniDpJJ55vtqebuacIioEVDT3NScwzOMmZ9soM63JcnKV5II68sw88q75pQHoPzMkmS2XvmS42jFZkTsqT4lspkUplRmck6WmNmW9zk10Dlup5dhDCdcD/2QYWrinvLUvzjpoinR1omrnqT//y0D/+8Mez0/liZb7hVrj+xvyfNiFs37rY9r3nqHSWSkPtQ+nQBE1lDS8Q3xnQ0ukBKbMEmi/lMdLCVudZ/Rrxx1gLGylWCXerO/4LzhJwlkx2lLPs9GvEeXuD2rgfDGldEdzX09cDmm142wytr6/3XHs4kb8HhrelIX97D6Tlm1teXNWr5O+qXuFW7zh034sb6P89vrbqu8X7/37a39IrbiRrYqi8avjRnd97NH1mw2juY9ofpB5Nv7nzxfpOzbuJZ5Olj+ycHNmleZXDb77wkycmXypUg5t7tb6eXqnk74YX3+RZsPV7o4n8baQPZijpxTcPJfJ3+Povtb+/Ssnf/nRvj2aG+7cMpyF+e4a13oCFrxbsoKceT8nekTevH/ne+PBLHdm789VKMZfSNShLh8che3v60kOFylsvjyQ/8o5OvidGR0ZynGZC8i5LLKc0Lnwnc2cQV2X3hhfGN7xw4FQwktJcJXadLRDlxkJG11zKq8RufufvVyB2fwBV7Z+QmIhd1/P2j20ZHR6B5qCJwhKcm0ZCUuoOX98Ruztf/Xwxb6aa+9zg4XHv7r6etDbgeXvpmvEClrj9YrKZTxtu2RRuInD5YHIlcPvdiiGCdPGI7wpb1TkaVIa5l0IAVkjb3uFVepDNjKRG9a1/f2jPfRseXvXwqp/sfHjXw9984JUxMSpGRgz/ADNYQ9yij20SL2bGxlMZu6W9nHG3a+49Qz3AS7zliY2piT+f+bcekkIpKZS4NSdTY3fqXkbQX682titluvdle0B28fAd+n5ipiRIBvT9M/4HuSLpp3uEu8X8d3zhTnr3Z3oIbR5GvleXwmUSUJLWnJgcGXIPizGd/OIbxVupMb8jaRNjfMlnkHoomQHS+9CAQJVmRwHT/N9/eNz/MDc/4f/k0dGXt5uToy9s+cndKdd7mGnGXfYjSb5C3NhaZP3Z3/T97Oltz635xxO3zD9wvLjVVcLVr5r1n+2benk+v6tRedrwq9mPLQO4Y5jnxcuZMRau3PEtT7AI3xRxx91Etl6jSD3U3AxGxv8kY1L+/kZtf6FPO/XmyCQh9YmUkq3WSxu0P0tBhvop8YSpvTrOshWKTjCWElf9fWY5ztiB8UT/5Eg9kazeJoz1/ntTI6Pj+kjaPazt70jWNUPe2BO5/u9Ojn780U3p8fHMfQdfPrNpk35g7InthiG8sc8rEXp45PRI/VUM9ec3pXZOjm5PkWgdGPKC3SPf22VM+KMZXXijGfFFpVh5WzAuGoqPplM6aOBLYHq9q6Mz6mdGCdbTwy+Mfm/n97a+9GU89q5e2KV+7K/QIo5R+Phf"
    "PPbgj1zI1HUdmarrZ9yDzJCL10PK/XzTULa5z3sUQqo/S6QwNLtJmVWl3cE4M+PSeN3DT3289Bjn0kAyu/7ZUrl27/lZIkwxe+1Y1ybHIUz7WJg2MlEjEaaUJbvvR0FIfvip8RNe5aadwROoLp2lus+3G8nP13q13p5sQOF9vaK3ZzVFXfjfGOhkPP3mmbeC8MyZ043DnJED8IY1iJ3zx45vHw0aDTNTVJfRpwYJ+qWqn+7CyYsBgLPMYJ0/kqS0n6aZII50gE3yneAZ8s2Ulu4buDBPeot4hhFTa9S9qglNo/atPpHqy2wtsVpT/jY33Gm2eezZAYGG63/28plHt7761i1rs+JoFibrwPHCX/zeLf/bPzz54098cO0nmiOVAZLKzR/86N6pTbubvc9RqWy3VC7Vo+s6y0djIM6M1l8YGa1Hx0htWZ0jNKe9SUZ2uQoB07NaxTnxa59e92bupde7XAjGgX69fP8Bf1BkH4EsY7mo6T2DUhYhFvW+3vOLr16fFnp6cPXqO5wbbrghfvjBB2+ghEyx9tSDlZI5+P/Uiukbh4Q+NFi55/47tv5h76t7Khv3/1H65Te/V7xpUNMHBnPmd8de25N/8i+LTXvxFYg9ncQe2unN7j4M+j09fmufwMPpcZDr7sPvSwk9lRq9cOa5Le8n4zg9vOUB+d9609t7tUxP7+JtfVq/3hPtoKee4PZelBzcte3QYw97o2lNTw0eixZmigszi+5OPBqDO/9bfTKVGdkJoxJgG4PFKy+PHnxh5CDsyc7zzvbk5NtRcCf3M5tfv/umQ/dLmUp9gBNqtbGxas0w3q4VdycNBJcjauAufpRBY6SROfiCKHD2Yu3QoVrt0OyhWnFP0sDJ3U/PTB6Kgrv7NBiIgbmXrgOB+fEid6/HfjtjGhP7+jXD6KNDW/wSp0/44ejjr++3+6kbz8sRAluMeftNTQfn9Oov9h5/5aUzh+65Y9Wf/Kejw2J/PRQHoKn0D+ayfanGwVfDeHzna/49GIL+wdh5NXQWL2Oigt3fy0m2HVaI2butUzPefd1cTOgNecr94ICG7iC7Rx983c+AADEmOGZ9UjyQocEl7VN4OyNH9y8sBA9yPcQNoE0zWxh7qFcRVPQhRke+ODKK0sD3h1Xe1o/+5AdT7R+91DwYjD3cT216nR8pP0KLQ4OwcJrhlet+/PPznzr73Mwq96NcshVEtX0n5u6abrYC/2NdYHSoAqbegmH+ce5BLDHzZEz1fYIyZVdkCgqG63+S65MOprl1+dJLDUDyqQHBOHrrsFEPszrh6NP9Ak1gKnkJd8bXZ7r9VWzj1LT7WS5Z/9HLZw7tfPWtw2uzhvhclqZHM1/46cP/cOifd//0x3/3Xwu02PT5Aarx4Cvt0Upen/DP7Bp5KvcFBrrRAP0oleyL/YoKU5ncyGh5TMov8cyJEtbP9H/mvkOPXj/6ZZ5FCx2uj9EyCp/4L4crvvtIWpiGFo/1aeAcf+8eTItUOl2spWq1t51nHuVxxSyZC+fbTVkeT2spI/3c5d2ZDbL4GL9MZTadwsuZK299lV8+L2nT3xtg7nrf4N6fyh+B1z3ejzeDRyUUffnXxpXgiW61EaqdHvka08GCjMDN9Z7sAjHzdJLlyX8uVv/lh4XDHVJ5ckhLDaR/eiqa2XVmoTiz6ymqO/0v8gSMiPbT/QoEauiNMrfKb+RFEOWR5VBg3oNXp/rSFy4BwGcAeip9LCoV7fhbJDEHrrd/vvOl57xvc4VNmCjPyb9+FrjpT2P4zrYPvlouHM0IQPLK/7vnw59d/JuLO1+qMOoOHSqOFIuHZp/DkzF4GjbO32Vzoy33O9yEnD8zbspjxMZI8o2eSZgx9S6b8GK8Il7snVGMmOa+Ph/BPOry4d4eXRuUY9sw2rr+Y7fDhbdJcGF5H3PhnvRQuvihDz1YyQ8MDv5DFWyYZ8sfbrvvof6tf/+3Dz60atsNk+5NEJkQ8as39E2mfu/JtS/s827W"
    "Nfz6xIL17G1P3vDDm/bfyvd/svuh2/4v8b4UCKxv289/H+y3F2bHlgfme3qFYr8/Z/ar+SvY75ptN933sJuw3wJx16m7mP2mBnc+1Dt8oHf4Y94dydsDma0j95jeru6jV0dmxXt7M2vX3vDYfbK3t/cD/D5Ob/n30QOpu1zFefcUtvx14eD370o4bzT83eF701u+C86btHzmTGvqOndP5/Ef/+mAebO4uzdhu72K7Y4x2zV69r5p6q7LbLc3FkbAXBfcoDB8cYuwVR0jB3oxWRqiy3TTvcf/95d+Aqa7+g+I6Y4R0+UJnx7o65k8OPxifGDLq2P38CSO/rbR+NuoUa83YsVyYW2Mkt3meq/OuIrlRgdfrXBsSb3VZbnM+vgrYbkQYFaX5aKana+W070lXfNenXaJ4xK/ICbH38RvQTg+sdvUYI6wf+Dv7nI/rPjK6TNv/VPwEyhN9Yc7ky/DDDn8SEaxsn/9r1+87T996tY/fvPRLR/luuutP//RH/zJ7/7g+1OTCZcdOQzNbwzWnvfWeIfLopvo5zIuuyLTcEp0uOwYeOV1Cxu+1xh7FVyWypagVJbRHW2yRjwWeb4HS5ANm94e8RkGYiL5adxTTBjsn/3+w49uHYYONdDDDNYcrKemhgbWrL3pljd/2r964/a15dGxMe/zA9TN7/7gD+797sDuDx5Pf4GfJ3+w5tGpXmgW+xP2murNpEeGt4ztl1/qpZnwbw/d8IcPeYq7vnTf/duuH/4y7vXsf//Dh274I+8rBhhf37Y//j+Isw4rzqrrPW8eVKzz5TX/+om/OPYok9B30zvOYj7sdccV+xnZ8t3MVx7jV73DX6ZXd+3/qnpVcPDqEDe5++lDhw6NPU7pg0cxo3L/YtzlPrGswhdG9n+NZvHgSf/rOkzX7MnoG8nrbf/5H4p/+IR3WFd08GRGSw2m/+qts8N/O3Jv+mBm61Pc2l/zPH06aRktnC9za5Seu/jdtDiyrPHe4f3fhNLSm379Jy++qPjod0aKuZGvfAuaee/Aff/fffc98G1ORp3IT0zUSJ/+3dWPfn8gfXSQWGj6q3s+9Mk/fvm0YqFG+r63/nzy+6vGEw76u2u2fT+bHr434aDRzpe2ZuxjJF6ye9L3rMlsTd+TI/6pZWX0PCe30vcMH0JyWfHO1g2F/x8pYxLK"
)


def _parse_atlas():
    raw = zlib.decompress(base64.b64decode("".join(ATLAS_B64)))
    pos = 0
    ncombo = raw[0]
    pos = 1
    fonts = {}
    order = ["N64", "H44", "D26", "C19", "S15", "B13", "R13", "B11", "R11"]
    for ci in range(ncombo):
        cap, face, ascent, nch = raw[pos], raw[pos + 1], raw[pos + 2], raw[pos + 3]
        pos += 4
        glyphs = {}
        for _ in range(nch):
            code, adv, x0, y0, gw, gh = raw[pos:pos + 6]
            pos += 6
            nbytes = (gw * gh + 7) // 8
            bits = raw[pos:pos + nbytes]
            pos += nbytes
            glyphs[chr(code)] = (adv, x0, y0, gw, gh, bits)
        fonts[order[ci]] = {"cap": cap, "ascent": ascent, "glyphs": glyphs}
    return fonts


FONTS = _parse_atlas()


def text_w(font, s):
    f = FONTS[font]
    total = 0
    for ch in s:
        g = f["glyphs"].get(ch)
        if g is None:
            ISSUES.append("missing glyph %r in %s" % (ch, font))
            total += f["cap"] // 2
        else:
            total += g[0]
    return total


def draw_text(cv, font, x, baseline, s, color, max_w=None):
    """Blit s with its left edge at x and its baseline at baseline."""
    f = FONTS[font]
    if max_w is not None and text_w(font, s) > max_w:
        ISSUES.append("overflow %s %r (%d > %d)" % (font, s, text_w(font, s), max_w))
    px = x
    for ch in s:
        g = f["glyphs"].get(ch)
        if g is None:
            px += f["cap"] // 2
            continue
        adv, x0, y0, gw, gh, bits = g
        top = baseline - f["ascent"] + y0
        for yy in range(gh):
            row = top + yy
            if row < 0 or row >= H:
                continue
            for xx in range(gw):
                bit = (bits[(yy * gw + xx) // 8] >> (7 - (yy * gw + xx) % 8)) & 1
                if bit:
                    cx = px + x0 + xx
                    if 0 <= cx < W:
                        put(cv, cx, row, color)
        px += adv
    return px - x


def draw_text_r(cv, font, right, baseline, s, color):
    return draw_text(cv, font, right - text_w(font, s), baseline, s, color)


def draw_text_c(cv, font, cx, baseline, s, color, max_w=None):
    return draw_text(cv, font, cx - text_w(font, s) // 2, baseline, s, color, max_w)


# ---------------------------------------------------------------- canvas
def new_canvas():
    cv = bytearray(W * H * 3)
    fill(cv, 0, 0, W, H, CREAM)
    return cv


def put(cv, x, y, color):
    if CLIP is not None:
        cx, cy, cw, ch = CLIP
        if not (cx <= x < cx + cw and cy <= y < cy + ch):
            return
    i = (y * W + x) * 3
    cv[i], cv[i + 1], cv[i + 2] = color


def fill(cv, x, y, w, h, color):
    if CLIP is not None:
        cx, cy, cw, ch = CLIP
        x, y = max(x, cx), max(y, cy)
        w = min(x + w, cx + cw) - x
        h = min(y + h, cy + ch) - y
        if w <= 0 or h <= 0:
            return
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        cv[i:i + len(row)] = row


def rect(cv, x, y, w, h, color, lw=1):
    fill(cv, x, y, w, lw, color)
    fill(cv, x, y + h - lw, w, lw, color)
    fill(cv, x, y, lw, h, color)
    fill(cv, x + w - lw, y, lw, h, color)


def panel(cv, x, y, w, h, edge=EDGE):
    fill(cv, x, y, w, h, WHITE)
    rect(cv, x, y, w, h, edge, 2)


def circle(cv, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
        fill(cv, cx - dx, yy, dx * 2 + 1, 1, color)


def ellipse(cv, cx, cy, rx, ry, color):
    for yy in range(cy - ry, cy + ry + 1):
        t = 1.0 - ((yy - cy) / ry) ** 2
        dx = int(rx * (t ** 0.5)) if t > 0 else 0
        fill(cv, cx - dx, yy, dx * 2 + 1, 1, color)


def line(cv, x0, y0, x1, y1, color, lw=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        fill(cv, x0, y0, lw, lw, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def poly(cv, pts, color):
    ys = [p[1] for p in pts]
    for yy in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill(cv, int(xs[i]), yy, int(xs[i + 1]) - int(xs[i]), 1, color)


def chip(cv, x, y, label):
    """Solid-colour status chip, 16px tall, B11 white text. Returns width."""
    w = text_w("B11", label) + 12
    fill(cv, x, y, w, 16, CHIP_FILL[label])
    draw_text(cv, "B11", x + 6, y + 13, label, WHITE)
    return w


# ---------------------------------------------------------------- PNG
def png_bytes(cv):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += cv[yy * W * 3:(yy + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- content
# (num, region, kind, kicker, headline-lines, body, chip, source, time,
#  badge, stat1, stat1label, stat2, stat2label, motif)
# Heroes 1-3, cards 4-15. ALSO 16-25 are (num, region, headline, chip,
# source, time) below. All ASCII; every time is a verified UTC time
# from SOURCES.md, else None (printed as a dash).
HEROES = [
    (1, "N AMER", "HUANG IN SENATE",
     ["CHIPS", "CHINA"],
     "Huang admits it; denies crime.",
     "REPORTED", "BBC", "23:02", "$149.68", "CLOSE", "-1.3%", "SHARES", "chip"),
    (2, "EUROPE", "RUSSIA STRIKES KYIV",
     ["4 DEAD", "IN KYIV"],
     "4 killed, 26 hurt in mall.",
     "REPORTED", "BBC", "22:21", "4", "KILLED", "26", "INJURED", "city"),
    (3, "N AMER", "CARNEY DROPS 2030",
     ["TARGET", "GONE"],
     "Canada to miss 2030 target.",
     "REPORTED", "BBC", "22:01", "25%", "CUT BY 2030", "169-153", "BILL PASSES", "leaf"),
]
CARDS = [
    (4, "N AMER", ("BITCOIN DIVES", "14% IN A DAY"), "CONFIRMED", "REUTERS",
     None, "BELOW $2T", "bars"),
    (5, "N AMER", ("BIG TECH:", "ENCRYPT NOW"), "REPORTED", "REUTERS",
     None, "AI ALARM", "shield"),
    (6, "AFRICA", ("100+ FEARED", "DEAD AT SEA"), "REPORTED", "BBC",
     None, "BOAT TRAGEDY", "waves"),
    (7, "OCEANIA", ("EL NINO", "STRONGEST EVER"), "OFFICIAL", "BBC",
     None, "UN DECLARES", "sun"),
    (8, "S ASIA", ("INDIA TO EXPAND", "PARLIAMENT"), "CONFIRMED", "REUTERS",
     None, "BILLS PASS", "ballot"),
    (9, "EUROPE", ("VUCIC PARTY", "TO BOYCOTT VOTE"), "CONFIRMED", "AP",
     None, "DEC 27 POLL", "ballot"),
    (10, "N AMER", ("CLIPPER BUZZES", "PAST EARTH"), "CONFIRMED", "AP",
     None, "TO JUPITER", "orbit"),
    (11, "OCEANIA", ("MURDOCH NEPHEW", "QUITS IN ROW"), "REPORTED", "BBC",
     "23:15", "RAPE REMARKS", "wave"),
    (12, "MID EAST", ("SYRIA NAVAL", "CHIEF KILLED"), "REPORTED", "BBC",
     "19:10", "SAUDI DRILL", "ship"),
    (13, "MID EAST", ("GAZA FLOODS", "DISPLACE MANY"), "REPORTED", "BBC",
     None, "BOY DROWNS", "rain"),
    (14, "E ASIA", ("CHINA TO RULE", "ON ROBOTS"), "REPORTED", "BBC",
     "18:53", "HUMAN-ROBOT", "robot"),
    (15, "EUROPE", ("REFS ADMIT", "GYOKERES ERROR"), "CONFIRMED", "AP",
     None, "NO REVIEW", "whistle"),
]
ALSO = [
    (16, "N AMER", "US jobless claims hit a 57-year low", "OFFICIAL", "REUTERS", None),
    (17, "EUROPE", "Audi, VW weigh $4bn US plant", "REPORTED", "REUTERS", None),
    (18, "LAT AM", "Chile frees French athletes over geoglyph", "CONFIRMED", "AP", None),
    (19, "LAT AM", "Argentina bid to halt Falklands drilling fails", "CONFIRMED", "BBC", None),
    (20, "EUROPE", "Norway ousts Nobel Peace Prize chair", "REPORTED", "BBC", None),
    (21, "LAT AM", "Paraguay ex-first lady charged", "REPORTED", "BBC", None),
    (22, "MID EAST", "EU boards suspect shadow ship", "REPORTED", "BBC", None),
    (23, "AFRICA", "122 bodies found in funeral probe", "REPORTED", "BBC", None),
    (24, "E ASIA", "StarHub sells Ensign stake, $255m", "REPORTED", "REUTERS", None),
    (25, "N AMER", "US court split over assault-rifle bans", "REPORTED", "BBC", None),
]
REGIONS = [("N AMER", 7), ("EUROPE", 5), ("E ASIA", 2), ("S ASIA", 1),
           ("MID EAST", 3), ("AFRICA", 2), ("LAT AM", 3), ("OCEANIA", 2)]
NUMBERS = [("25", "STORIES TODAY"), ("8", "WORLD REGIONS"),
           ("4", "KILLED IN KYIV"), ("14%", "BITCOIN FALL"),
           ("100", "FEARED DEAD AT SEA")]
TIMELINE = [("18:53", "ROBOTS"), ("19:10", "SYRIA"),
            ("22:01", "CARNEY"), ("22:21", "KYIV"),
            ("23:02", "HUANG"), ("23:15", "MURDOCH")]
EXCLUDED = [
    ("Ethiopia: Abiy to be president", "BBC, 2 Dec", "OTHER DAY"),
    ("Kim arrives in Beijing (state visit)", "BBC, 1 Dec", "OTHER DAY"),
    ("25 killed across Ukraine (Wed)", "BBC, 2 Dec", "OTHER DAY"),
    ("Senegal boat: 'hundreds feared dead'", "same as No. 6", "DUPLICATE"),
]
# Map pins: (story num, lon, lat)
PINS = [(1, -77, 39), (2, 30, 50), (3, -62, 50), (4, -74, 41),
        (5, -122, 37), (6, -17, 19), (7, -150, 0), (8, 77, 29),
        (9, 20, 45), (10, -92, 20), (11, 151, -34), (12, 39, 21),
        (13, 34, 31), (14, 121, 31), (15, -2, 53)]


# ---------------------------------------------------------------- motifs
def draw_motif(cv, x, y, w, h, motif, base):
    global CLIP
    old = CLIP
    CLIP = (x, y, w, h)
    try:
        _motif(cv, x, y, w, h, motif, base)
    finally:
        CLIP = old


def _motif(cv, x, y, w, h, motif, base):
    fill(cv, x, y, w, h, base)
    cx, cy = x + w // 2, y + h // 2
    if motif == "chip":
        fill(cv, x, y, w, h, (12, 26, 54))
        for i in range(5):
            line(cv, x + 12 + i * 14, y + 8, x + 12 + i * 14, y + h - 8, (212, 175, 55), 2)
        fill(cv, cx - 26, cy - 18, 52, 36, (212, 175, 55))
        fill(cv, cx - 18, cy - 10, 36, 20, (12, 26, 54))
        draw_text_c(cv, "B11", cx, cy + 4, "AI", (212, 175, 55))
    elif motif == "city":
        fill(cv, x, y, w, h, (52, 58, 74))
        for i, bh in enumerate((34, 52, 44, 62, 38)):
            fill(cv, x + 14 + i * 22, y + h - bh, 16, bh, (24, 28, 40))
        circle(cv, cx + 44, cy - 6, 12, (240, 120, 40))
        circle(cv, cx + 44, cy - 6, 6, (250, 200, 60))
        for i in range(3):
            circle(cv, x + 30 + i * 10, y + 14 + i * 4, 7, (200, 200, 200))
    elif motif == "train":
        fill(cv, x, y, w, h, (74, 24, 24))
        poly(cv, [(x, y + h), (x + 60, y + 18), (x + 120, y + h)], (40, 60, 90))
        poly(cv, [(x + w - 130, y + h), (x + w - 60, y + 22), (x + w, y + h)], (40, 60, 90))
        fill(cv, cx - 70, cy - 12, 140, 30, (178, 34, 34))
        fill(cv, cx - 70, cy - 12, 140, 6, (212, 175, 55))
        for i in range(4):
            fill(cv, cx - 58 + i * 32, cy - 2, 20, 12, (255, 240, 180))
        fill(cv, x, y + h - 8, w, 4, (40, 40, 40))
    elif motif == "bars":
        fill(cv, x, y, w, h, (16, 32, 60))
        for i, bh in enumerate((10, 16, 24, 34, 46)):
            fill(cv, x + 16 + i * 18, y + h - 6 - bh, 12, bh, (220, 60, 60))
        line(cv, x + 8, y + 10, x + w - 8, y + h - 12, (255, 255, 255), 2)
    elif motif == "shield":
        fill(cv, x, y, w, h, (18, 60, 90))
        poly(cv, [(cx, y + 6), (cx + 20, y + 14), (cx + 20, y + h - 16),
                  (cx, y + h - 6), (cx - 20, y + h - 16), (cx - 20, y + 14)],
             (212, 175, 55))
        line(cv, cx - 10, cy + 2, cx - 2, cy + 10, WHITE, 3)
        line(cv, cx - 2, cy + 10, cx + 12, cy - 8, WHITE, 3)
    elif motif == "waves":
        fill(cv, x, y, w, h, (16, 80, 130))
        for r in range(3):
            yy = y + 12 + r * 16
            for xx in range(x + 6, x + w - 6, 24):
                line(cv, xx, yy, xx + 12, yy + 6, WHITE, 2)
                line(cv, xx + 12, yy + 6, xx + 24, yy, WHITE, 2)
        circle(cv, cx, cy - 4, 8, (255, 255, 255))
    elif motif == "sun":
        fill(cv, x, y, w, h, (200, 110, 30))
        circle(cv, cx, cy, 16, (255, 220, 90))
        for i in range(8):
            a = i * 0.785
            line(cv, cx + int(22 * math.cos(a)), cy + int(22 * math.sin(a)),
                 cx + int(30 * math.cos(a)), cy + int(30 * math.sin(a)), (255, 220, 90), 2)
        fill(cv, x, y + h - 14, w, 14, (120, 60, 20))
    elif motif == "ballot":
        fill(cv, x, y, w, h, (40, 80, 120))
        fill(cv, cx - 24, cy - 4, 48, 30, (240, 240, 240))
        fill(cv, cx - 24, cy - 4, 48, 6, (178, 34, 34))
        line(cv, cx - 8, cy - 22, cx + 8, cy - 6, WHITE, 3)
        fill(cv, cx - 14, cy - 26, 28, 12, WHITE)
    elif motif == "orbit":
        fill(cv, x, y, w, h, (10, 16, 40))
        for i in range(40):
            a = i * 0.157
            put(cv, cx + int(26 * math.cos(a)), cy + int(10 * math.sin(a)), (200, 200, 200))
        circle(cv, cx, cy, 12, (200, 120, 50))
        circle(cv, cx + 26, cy - 8, 4, WHITE)
    elif motif == "leaf":
        fill(cv, x, y, w, h, (30, 100, 60))
        ellipse(cv, cx, cy, 22, 12, (120, 200, 90))
        line(cv, cx - 22, cy, cx + 22, cy, (30, 100, 60), 2)
        line(cv, cx + 20, cy, cx + 30, cy + 12, (120, 200, 90), 2)
    elif motif == "ship":
        fill(cv, x, y, w, h, (20, 70, 110))
        poly(cv, [(cx - 30, cy + 4), (cx + 30, cy + 4), (cx + 20, cy + 18),
                  (cx - 20, cy + 18)], (140, 140, 140))
        line(cv, cx, cy - 18, cx, cy + 4, WHITE, 3)
        fill(cv, cx + 2, cy - 18, 18, 12, RED)
        for r in range(2):
            yy = y + h - 8 - r * 6
            for xx in range(x + 6, x + w - 6, 24):
                line(cv, xx, yy, xx + 12, yy + 4, WHITE, 2)
                line(cv, xx + 12, yy + 4, xx + 24, yy, WHITE, 2)
    elif motif == "rain":
        fill(cv, x, y, w, h, (60, 80, 110))
        ellipse(cv, cx - 12, cy - 6, 22, 10, (220, 220, 220))
        ellipse(cv, cx + 12, cy - 2, 20, 10, (200, 200, 200))
        for i in range(5):
            line(cv, x + 14 + i * 14, cy + 10, x + 10 + i * 14, cy + 22, (150, 200, 255), 2)
    elif motif == "robot":
        fill(cv, x, y, w, h, (70, 70, 90))
        line(cv, cx, cy - 22, cx, cy - 12, (200, 200, 200), 2)
        circle(cv, cx, cy - 24, 3, RED)
        fill(cv, cx - 20, cy - 12, 40, 26, (180, 180, 190))
        circle(cv, cx - 9, cy - 1, 4, (20, 200, 220))
        circle(cv, cx + 9, cy - 1, 4, (20, 200, 220))
        line(cv, cx - 8, cy + 8, cx + 8, cy + 8, (60, 60, 70), 2)
    elif motif == "whistle":
        fill(cv, x, y, w, h, (30, 110, 50))
        for i in range(6):
            fill(cv, x, y + i * 8, w, 3, (255, 255, 255))
        circle(cv, cx, cy, 14, (240, 240, 240))
        circle(cv, cx, cy, 7, (30, 110, 50))
        fill(cv, cx + 10, cy - 4, 22, 8, (240, 240, 240))


# ---------------------------------------------------------------- sections
def masthead(cv):
    fill(cv, 0, 0, W, 78, NAVY)
    draw_text(cv, "B13", 16, 20, "THE WORLD IN ONE DAY", (200, 210, 235))
    draw_text(cv, "H44", 16, 64, "Friday 4 December 2026", WHITE)
    draw_text_r(cv, "B13", 1008, 24, "25 STORIES", WHITE)
    draw_text_r(cv, "B13", 1008, 42, "8 REGIONS", (200, 210, 235))
    draw_text_r(cv, "R11", 1008, 60, "FRIDAY EDITION", (200, 210, 235))
    fill(cv, 0, 78, W, 20, RED)
    draw_text(cv, "B13", 16, 92, "THE DAY IN ONE PICTURE", WHITE)
    draw_text_r(cv, "B13", 1008, 92, "CHECKED AGAINST THE WIRES", WHITE)


def numbers_band(cv):
    fill(cv, 0, 98, W, 96, NAVY)
    cw = 1000 // 5
    for i, (num, label) in enumerate(NUMBERS):
        x = 12 + i * cw
        draw_text_c(cv, "N64", x + cw // 2, 168, num, WHITE)
        draw_text_c(cv, "R11", x + cw // 2, 190, label, (200, 210, 235))
        if i:
            fill(cv, x, 112, 2, 82, NAVY2)


def strips(cv):
    panel(cv, 12, 198, 1000, 22)
    x = 24
    draw_text(cv, "B11", x, 215, "REGIONS", INK)
    x += text_w("B11", "REGIONS") + 14
    for name, n in REGIONS:
        circle(cv, x + 5, 210, 4, REGION_FILL[name])
        draw_text(cv, "B11", x + 13, 215, "%s %d" % (name, n), INK)
        x += 13 + text_w("B11", "%s %d" % (name, n)) + 14
    panel(cv, 12, 224, 1000, 22)
    x = 24
    draw_text(cv, "B13", x, 241, "UTC", INK)
    x += text_w("B13", "UTC") + 14
    for t, label in TIMELINE:
        draw_text(cv, "B11", x, 241, t, RED)
        x += text_w("B11", t) + 6
        draw_text(cv, "R11", x, 241, label, INK)
        x += text_w("R11", label) + 18


def heroes(cv):
    y0 = 252
    for i, h in enumerate(HEROES):
        (num, region, kicker, lines, body, chip_lab, source, t,
         s1, l1, s2, l2, motif) = h
        x = 12 + i * 336
        panel(cv, x, y0, 328, 232)
        draw_motif(cv, x + 2, y0 + 2, 324, 80, motif, REGION_FILL[region])
        draw_text(cv, "B11", x + 12, y0 + 78, "NO. %d" % num, WHITE)
        draw_text_r(cv, "B11", x + 316, y0 + 78, source + " | " + region, WHITE)
        draw_text(cv, "B13", x + 12, y0 + 100, kicker, RED)
        if t:
            draw_text_r(cv, "B11", x + 316, y0 + 100, t + " UTC", RED)
        draw_text(cv, "H44", x + 12, y0 + 144, lines[0], INK, max_w=304)
        draw_text(cv, "H44", x + 12, y0 + 190, lines[1], INK, max_w=304)
        draw_text(cv, "R13", x + 12, y0 + 208, body, INK, max_w=304)
        ry = y0 + 214
        tx = x + 12
        tx += chip(cv, tx, ry, chip_lab) + 8
        draw_text(cv, "B13", tx, ry + 13, s1, INK)
        tx += text_w("B13", s1) + 6
        draw_text(cv, "R11", tx, ry + 13, l1, GREY)


def cards(cv):
    y0 = 490
    for i, c in enumerate(CARDS):
        (num, region, lines, chip_lab, source, t, badge, motif) = c
        x = 12 + (i % 3) * 336
        y = y0 + (i // 3) * 84
        panel(cv, x, y, 328, 78)
        draw_motif(cv, x + 2, y + 2, 324, 12, motif, REGION_FILL[region])
        fill(cv, x + 4, y + 2, 18, 12, INK)
        draw_text(cv, "B11", x + 10, y + 13, "%d" % num, WHITE)
        bw = text_w("B11", badge) + 10
        fill(cv, x + 318 - bw, y + 2, bw, 12, INK)
        draw_text_r(cv, "B11", x + 318, y + 13, badge, WHITE)
        draw_text(cv, "C19", x + 10, y + 36, lines[0], INK, max_w=308)
        draw_text(cv, "C19", x + 10, y + 58, lines[1], INK, max_w=308)
        cw = chip(cv, x + 10, y + 60, chip_lab)
        if t:
            draw_text(cv, "B11", x + 10 + cw + 6, y + 73, t, RED)
        draw_text_r(cv, "R11", x + 318, y + 73, source, GREY)


def also(cv):
    y0 = 822
    draw_text(cv, "S15", 12, y0 + 15, "10 MORE STORIES", INK)
    draw_text_r(cv, "R11", 1012, y0 + 15, "EVERY ONE CHECKED", GREY)
    fill(cv, 12, y0 + 22, 1000, 2, NAVY)
    for i, a in enumerate(ALSO):
        (num, region, headline, chip_lab, source, t) = a
        col = i % 2
        row = i // 2
        x = 12 + col * 506
        y = y0 + 24 + row * 14
        draw_text(cv, "B11", x, y + 12, "%d" % num, RED)
        tx = x + 24
        draw_text(cv, "B11", tx, y + 12, t if t else "-", GREY)
        tx += 44
        tx += chip(cv, tx, y, chip_lab) + 8
        draw_text(cv, "R11", tx, y + 12, headline, INK)
        draw_text_r(cv, "R11", x + 494, y + 12, source, GREY)


def world_map(cv):
    x0, y0, w, h = 12, 918, 500, 100
    panel(cv, x0, y0, w, h)
    draw_text(cv, "S15", x0 + 10, y0 + 16, "WHERE IT HAPPENED", INK)
    mx, my, mw, mh = x0 + 8, y0 + 22, w - 16, h - 30
    # Schematic continents (rough lon/lat polygons, drawn as blobs).
    conts = [
        [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 62),
         (-55, 47), (-70, 42), (-80, 32), (-97, 26), (-105, 20), (-115, 30),
         (-125, 40), (-145, 60), (-165, 60)],
        [(-80, 10), (-60, 8), (-50, 0), (-40, -5), (-35, -10), (-45, -25),
         (-55, -35), (-65, -40), (-70, -20), (-75, -5)],
        [(-10, 36), (0, 43), (10, 45), (20, 45), (30, 41), (30, 36),
         (20, 36), (10, 38), (0, 36), (-10, 37)],
        [(-18, 35), (-10, 30), (-5, 35), (10, 37), (20, 32), (30, 31),
         (35, 28), (43, 12), (51, 11), (48, -5), (40, -15), (35, -25),
         (20, -35), (15, -25), (12, -18), (10, -5), (-8, 5), (-15, 15)],
        [(60, 70), (90, 75), (120, 77), (160, 70), (180, 66), (170, 60),
         (160, 55), (140, 45), (130, 35), (120, 30), (110, 20), (100, 8),
         (95, 15), (85, 20), (75, 8), (65, 25), (55, 25), (45, 30),
         (40, 40), (45, 55), (55, 65)],
        [(114, -22), (124, -15), (134, -12), (142, -11), (150, -22),
         (153, -28), (146, -39), (136, -35), (126, -32), (116, -35),
         (114, -30)],
    ]
    for cont in conts:
        pts = [(mx + int((lon + 180) / 360 * mw),
                my + int((90 - lat) / 180 * mh)) for lon, lat in cont]
        poly(cv, pts, (190, 200, 210))
    for num, lon, lat in PINS:
        px = mx + int((lon + 180) / 360 * mw)
        py = my + int((90 - lat) / 180 * mh)
        circle(cv, px, py, 9, RED)
        draw_text_c(cv, "B11", px, py + 4, "%d" % num, WHITE)


def date_check(cv):
    x0, y0, w, h = 520, 918, 492, 100
    fill(cv, x0, y0, w, h, CHARCOAL)
    rect(cv, x0, y0, w, h, EDGE, 2)
    draw_text(cv, "S15", x0 + 10, y0 + 16, "DATE CHECK - LEFT OUT", WHITE)
    draw_text_r(cv, "R11", x0 + w - 10, y0 + 16, "4 ITEMS", (200, 200, 200))
    for i, (item, src, tag) in enumerate(EXCLUDED):
        y = y0 + 30 + i * 13
        draw_text(cv, "R11", x0 + 10, y, item, WHITE)
        draw_text(cv, "R11", x0 + 300, y, src, (200, 200, 200))
        draw_text_r(cv, "B11", x0 + w - 10, y, tag, (255, 170, 60))
    draw_text(cv, "R11", x0 + 10, y0 + 86,
              "CONFIRMED = several outlets - OFFICIAL = authority",
              (200, 200, 200), max_w=w - 20)
    draw_text(cv, "R11", x0 + 10, y0 + 97,
              "REPORTED = one outlet - CLAIM = one side only",
              (200, 200, 200), max_w=w - 20)


# ---------------------------------------------------------------- build
def build():
    # Counts audit: numbering continuous, region sums, stated counts.
    nums = [h[0] for h in HEROES] + [c[0] for c in CARDS] + [a[0] for a in ALSO]
    if nums != list(range(1, 26)):
        ISSUES.append("numbering not continuous 1-25: %r" % (nums,))
    counts = {}
    for _, r, *_ in HEROES + CARDS:
        counts[r] = counts.get(r, 0) + 1
    for _, r, *_ in ALSO:
        counts[r] = counts.get(r, 0) + 1
    for name, n in REGIONS:
        if counts.get(name, 0) != n:
            ISSUES.append("region %s: strip says %d, counted %d" % (name, n, counts.get(name, 0)))
    if sum(n for _, n in REGIONS) != 25:
        ISSUES.append("region strip sums to %d, not 25" % sum(n for _, n in REGIONS))
    cv = new_canvas()
    masthead(cv)
    numbers_band(cv)
    strips(cv)
    heroes(cv)
    cards(cv)
    also(cv)
    world_map(cv)
    date_check(cv)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    data = png_bytes(cv)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    os.chmod(path, 0o644)
    import hashlib
    print("entry.png bytes:", len(data))
    print("sha256:", hashlib.sha256(data).hexdigest())
    print("FIT-CHECK issues:", len(ISSUES))
    for issue in ISSUES:
        print("  ISSUE:", issue)
    if ISSUES:
        sys.exit(2)


if __name__ == "__main__":
    main()
