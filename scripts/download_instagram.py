"""Download selected Instagram CDN images locally for the Camisa 10 demo."""
from __future__ import annotations

import json
import os
import re
import urllib.request

OUT = r"C:\Users\Sntxz\Desktop\Camisa 10\assets\images"
BRAND = r"C:\Users\Sntxz\Desktop\Camisa 10\assets\brand"
os.makedirs(OUT, exist_ok=True)
os.makedirs(BRAND, exist_ok=True)

# URLs captured from the official @c10pirassununga profile in-browser.
# Prefer posts authored by Camisa 10 / football content.
ITEMS = [
    {
        "name": "logo-profile.jpg",
        "dir": BRAND,
        "url": "https://scontent.cdninstagram.com/v/t51.2885-19/82544841_3354460841291698_4926596976234987520_n.jpg?stp=dst-jpg_s320x320_tt6&_nc_cat=103&ccb=7-5&_nc_sid=669407&_nc_ohc=FWgNpoO1r6AQ7kNvwEiF_Jk&_nc_oc=AdpUTvYlgE0LEtrZHKLHxqMC8SqtnxpMQAE29Cag2uZk81kvmkP7Eh2j2m7tYHJTCk1n7L1TRWgrvKU8IIeJRe9t&_nc_zt=24&_nc_ht=scontent.cdninstagram.com&oh=00_AQWKyfWLC0tsgoIEiMtvDzARo7MZpoOl2ifbBZ6oWaoXhQ&oe=6B188BA0",
        "alt": "profile",
    },
    {
        "name": "galeria-01.jpg",
        "dir": OUT,
        "url": "https://scontent.cdninstagram.com/v/t51.82787-15/902949137_18120850345956752_1264977777629066128_n.jpg?stp=dst-jpg_e35_s1080x1080_tt6&_nc_cat=101&ccb=7-5&_nc_sid=18de74&_nc_ohc=PnJ8rTtGnI8Q7kNvwG61Qhw&_nc_oc=Adq7vBRlfWyY_CuKSGQwH3UT8ZtjTUFEL3D4kYRHx9ptppPpOYHfeTPgvalLbwflIx_GT3w1HXLuWTbSI7CbFTTd&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&oh=00_AQUbKo5n5JDcpceBiTF_tYdkBEj_cDqgPvbK_ASxisQmcQ&oe=6B189389",
        "alt": "Photo by Camisa 10",
    },
    {
        "name": "galeria-02.jpg",
        "dir": OUT,
        "url": "https://scontent.cdninstagram.com/v/t51.82787-15/893315861_18119552707956752_4613091504328453265_n.jpg?stp=dst-jpg_e35_s1080x1080_tt6&_nc_cat=105&ccb=7-5&_nc_sid=18de74&_nc_ohc=typHMgRJQ3UQ7kNvwHO0OtG&_nc_oc=Ado00BTCEFB560nmcPQUQ6EpcooF_mVwL55UL53V4op37y-Rjn2Z1_WWaDsKlaKRHy_Ld7EyvNMYxwEnB128oN4z&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&oh=00_AQWLu62v1UlWtdzn2I7O2Lftp-Dqv5apymlSdh2r1xMgVA&oe=6B187F6E",
        "alt": "Photo by Camisa 10 jersey",
    },
    {
        "name": "galeria-03.jpg",
        "dir": OUT,
        "url": "https://scontent.cdninstagram.com/v/t51.82787-15/893489164_18119549947956752_4125322247293341054_n.jpg?stp=dst-jpg_e35_s1080x1080_tt6&_nc_cat=109&ccb=7-5&_nc_sid=18de74&_nc_ohc=k6aUG4wQ2ywQ7kNvwHhW6Bm&_nc_oc=Adr6oL9XUCll-Ro0HoBJJ3d2h2TM8Jg1Wx-dkr_peBkjG1e_L0Bxu_1I2LXLgcaa1TIE0-ZQTnQvLhwpiPn1iaoy&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&oh=00_AQXK_X605T_C-0dx4aphBvMleFKYNRmg3kGYZjxulsanGQ&oe=6B188AD2",
        "alt": "Photo by Camisa 10 soccer",
    },
    {
        "name": "galeria-04.jpg",
        "dir": OUT,
        "url": "https://scontent.cdninstagram.com/v/t51.82787-15/858281221_18117688318956752_8872171630422587522_n.jpg?stp=dst-jpg_e35_s1080x1080_tt6&_nc_cat=106&ccb=7-5&_nc_sid=18de74&_nc_ohc=8TNzgRnYHvAQ7kNvwF750O6&_nc_oc=AdroarMqe9-DzxbH5IyWIbB-Tt3Xe8hS3HslkPH7O4zr0v1PwdoVA0LONl7_CEZC0-Oopy7sUAqhZJ3M6cXl5R46&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&oh=00_AQW9YxGPqb4xRWsrBbZbv51mwBe1SKGVG-ypxLMDcVsGpg&oe=6B18753E",
        "alt": "Photo by Camisa 10 stadium",
    },
    {
        "name": "galeria-05.jpg",
        "dir": OUT,
        "url": "https://scontent.cdninstagram.com/v/t51.82787-15/857765015_18117267502956752_3144547673113078211_n.jpg?stp=dst-jpg_e35_s1080x1080_tt6&_nc_cat=103&ccb=7-5&_nc_sid=18de74&_nc_ohc=krxinHcdxNgQ7kNvwGvlaq7&_nc_oc=AdqwjFMzIy1VngZeJZ26QRioq51jeFqNcKV8fG7HbiJiD1Ls6l4UO2Y1neEpQ29Sp2bYs_JlT6OGGXBa62vknn3J&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&oh=00_AQWJ8vaWtOKSRHOKdzdxH5OlkfhLNiw9ikm85oSKuGv80g&oe=6B188D89",
        "alt": "Photo by Camisa 10",
    },
    {
        "name": "galeria-06.jpg",
        "dir": OUT,
        "url": "https://scontent.cdninstagram.com/v/t51.82787-15/858873911_18117267373956752_6583360541234915484_n.jpg?stp=dst-jpg_e35_s1080x1080_tt6&_nc_cat=104&ccb=7-5&_nc_sid=18de74&_nc_ohc=WUJsy3a_EwUQ7kNvwFN85DH&_nc_oc=Adr11kYXwOm7SdL3S8vOhmVjaYOaMPeKw4uWtfeed2z6EMHckksSmkrmB4v-4PW2GDSuSqObzADIOdWp8MqXUXRV&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&oh=00_AQWHNVPPVqD2psul7Jxii99DTYLeifXmAipyC0Wic3q8oQ&oe=6B186C23",
        "alt": "Photo by Camisa 10",
    },
    {
        "name": "galeria-07.jpg",
        "dir": OUT,
        "url": "https://scontent.cdninstagram.com/v/t51.82787-15/933499900_17921894541537543_6288360086968408122_n.jpg?stp=dst-jpg_e35_s1080x1080_tt6&_nc_cat=109&ccb=7-5&_nc_sid=18de74&_nc_ohc=I_HTsP2GdYQQ7kNvwExeJVQ&_nc_oc=AdqSTazwR_PPJloNScWAhKdoljEQKBni0f8cQYlS8rDaFraQkBMGv9Yz6MaVuA9t5esg1_43KAZDorXuXjAfjd_3&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&oh=00_AQVnJ1CzhfoWbBvfr9-T6HyQ1VP9MNlWAoVPuyDWd9n-TA&oe=6B186929",
        "alt": "Photo football",
    },
    {
        "name": "galeria-08.jpg",
        "dir": OUT,
        "url": "https://scontent.cdninstagram.com/v/t51.82787-15/901955722_18203660140377429_5489416202071208053_n.webp?stp=dst-jpg_e35_s1080x1080_tt6&_nc_cat=104&ccb=7-5&_nc_sid=18de74&_nc_ohc=hwR0HEpmlW0Q7kNvwFlpRnQ&_nc_oc=AdoHGtEBmHkxQJFMuTV9XBwpjmsM_pFaClQo-v-rTzec-q2g7IzMG83CtQhm0_R8jKThfKxlhdA3UYLDrEmB9wwu&_nc_zt=23&_nc_ht=scontent.cdninstagram.com&oh=00_AQVWAjnUXQlajD2V5kKSWv-HGNRA3aS0ER8ac1IzXbp1aQ&oe=6B186BB4",
        "alt": "Photo football soccer",
    },
]


def upscale_url(url: str) -> str:
    url = re.sub(r"s640x640", "s1080x1080", url)
    url = re.sub(r"s150x150", "s320x320", url)
    return url


def download(item: dict) -> bool:
    url = upscale_url(item["url"])
    path = os.path.join(item["dir"], item["name"])
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/122.0.0.0 Safari/537.36"
            ),
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
            "Referer": "https://www.instagram.com/",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        if len(data) < 2000:
            print("too small", item["name"], len(data))
            return False
        with open(path, "wb") as f:
            f.write(data)
        print("ok", item["name"], len(data))
        return True
    except Exception as exc:  # noqa: BLE001
        print("fail", item["name"], exc)
        # fallback original url
        try:
            req2 = urllib.request.Request(
                item["url"],
                headers={
                    "User-Agent": req.get_header("User-agent"),
                    "Referer": "https://www.instagram.com/",
                },
            )
            with urllib.request.urlopen(req2, timeout=30) as resp:
                data = resp.read()
            with open(path, "wb") as f:
                f.write(data)
            print("ok-fallback", item["name"], len(data))
            return True
        except Exception as exc2:  # noqa: BLE001
            print("fail2", item["name"], exc2)
            return False


def main() -> None:
    results = {item["name"]: download(item) for item in ITEMS}
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
