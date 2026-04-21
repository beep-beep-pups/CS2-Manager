import json

teams_data = [
    {
        "name": "Team Vitality",
        "budget": 1200,
        "players": [
            {"name": "apEX", "position": "IGL", "skill": 89, "price": 118},
            {"name": "ropz", "position": "Rifler", "skill": 96, "price": 106},
            {"name": "ZywOo", "position": "AWPer", "skill": 99, "price": 110},
            {"name": "flameZ", "position": "Rifler", "skill": 97, "price": 110},
            {"name": "mezii", "position": "Rifler", "skill": 97, "price": 82}
        ]
    },
    {
        "name": "Team Spirit",
        "budget": 1050,
        "players": [
            {"name": "sh1ro", "position": "AWPer", "skill": 93, "price": 112},
            {"name": "magixx", "position": "IGL", "skill": 87, "price": 104},
            {"name": "tNIR", "position": "Rifler", "skill": 90, "price": 100},
            {"name": "zont1x", "position": "Rifler", "skill": 92, "price": 106},
            {"name": "donk", "position": "Rifler", "skill": 100, "price": 82}
        ]
    },
    {
        "name": "Falcons",
        "budget": 1050,
        "players": [
            {"name": "mONESY", "position": "AWPer", "skill": 97, "price": 112},
            {"name": "karrigan", "position": "IGL", "skill": 85, "price": 104},
            {"name": "NIKo", "position": "Rifler", "skill": 95, "price": 100},
            {"name": "TeSeS", "position": "Rifler", "skill": 92, "price": 106},
            {"name": "kyousuke", "position": "Rifler", "skill": 94, "price": 82}
        ]
    },
    {
        "name": "Natus Vincere",
        "budget": 1050,
        "players": [
            {"name": "w0nderful", "position": "AWPer", "skill": 90, "price": 112},
            {"name": "Aleksib", "position": "IGL", "skill": 91, "price": 104},
            {"name": "b1t", "position": "Rifler", "skill": 95, "price": 100},
            {"name": "iM", "position": "Rifler", "skill": 89, "price": 106},
            {"name": "makazze", "position": "Rifler", "skill": 96, "price": 82}
        ]
    },
    {
        "name": "MOUZ",
        "budget": 1050,
        "players": [
            {"name": "torzsi", "position": "AWPer", "skill": 90, "price": 112},
            {"name": "Spinx", "position": "IGL", "skill": 92, "price": 104},
            {"name": "jL", "position": "Rifler", "skill": 97, "price": 100},
            {"name": "xelex", "position": "Rifler", "skill": 85, "price": 106},
            {"name": "xertioN", "position": "Rifler", "skill": 93, "price": 82}
        ]
    },
    {
        "name": "FURIA",
        "budget": 1050,
        "players": [
            {"name": "molodoy", "position": "AWPer", "skill": 92, "price": 112},
            {"name": "FalleN", "position": "IGL", "skill": 90, "price": 104},
            {"name": "KSCERATO", "position": "Rifler", "skill": 94, "price": 100},
            {"name": "yuurih", "position": "Rifler", "skill": 94, "price": 106},
            {"name": "YEKINDAR", "position": "Rifler", "skill": 96, "price": 82}
        ]
    },
    {
        "name": "PARIVISION",
        "budget": 1050,
        "players": [
            {"name": "nota", "position": "Rifler", "skill": 96, "price": 112},
            {"name": "jame", "position": "IGL", "skill": 98, "price": 104},
            {"name": "BELCHONOKK", "position": "Rifler", "skill": 93, "price": 100},
            {"name": "zweih", "position": "Rifler", "skill": 95, "price": 106},
            {"name": "xiELO", "position": "Rifler", "skill": 94, "price": 82}
        ]
    },
    {
        "name": "The MongolZ",
        "budget": 1050,
        "players": [
            {"name": "910", "position": "AWPer", "skill": 91, "price": 112},
            {"name": "bLitz", "position": "IGL", "skill": 89, "price": 104},
            {"name": "Techno", "position": "Rifler", "skill": 90, "price": 100},
            {"name": "mzinho", "position": "Rifler", "skill": 88, "price": 106},
            {"name": "cobrazzera", "position": "Rifler", "skill": 88, "price": 82}
        ]
    },
    {
        "name": "FaZe Clan",
        "budget": 1050,
        "players": [
            {"name": "broky", "position": "AWPer", "skill": 85, "price": 112},
            {"name": "", "position": "IGL", "skill": 89, "price": 104},
            {"name": "frozen", "position": "Rifler", "skill": 93, "price": 100},
            {"name": "jcobbb", "position": "Rifler", "skill": 89, "price": 106},
            {"name": "Twistzz", "position": "Rifler", "skill": 94, "price": 82}
        ]
    },
    {
        "name": "FUT",
        "budget": 1050,
        "players": [
            {"name": "cmtry", "position": "AWPer", "skill": 90, "price": 112},
            {"name": "Krabeni", "position": "IGL", "skill": 88, "price": 104},
            {"name": "lauNX", "position": "Rifler", "skill": 85, "price": 100},
            {"name": "dziugss", "position": "Rifler", "skill": 88, "price": 106},
            {"name": "dem0n", "position": "Rifler", "skill": 87, "price": 82}
        ]
    },
    {
        "name": "G2",
        "budget": 1050,
        "players": [
            {"name": "SunPayus", "position": "AWPer", "skill": 83, "price": 112},
            {"name": "huNter", "position": "IGL", "skill": 87, "price": 104},
            {"name": "NertZ", "position": "Rifler", "skill": 95, "price": 100},
            {"name": "HeavyGod", "position": "Rifler", "skill": 91, "price": 106},
            {"name": "MATYS", "position": "Rifler", "skill": 85, "price": 82}
        ]
    },
    {
        "name": "Astralis",
        "budget": 1050,
        "players": [
            {"name": "phzy", "position": "AWPer", "skill": 87, "price": 112},
            {"name": "HooXi", "position": "IGL", "skill": 85, "price": 104},
            {"name": "jabbi", "position": "Rifler", "skill": 88, "price": 100},
            {"name": "Staehr", "position": "Rifler", "skill": 85, "price": 106},
            {"name": "ryu", "position": "Rifler", "skill": 80, "price": 82}
        ]
    },
    {
        "name": "Aurora",
        "budget": 1050,
        "players": [
            {"name": "woxic", "position": "AWPer", "skill": 91, "price": 112},
            {"name": "MAJ3R", "position": "IGL", "skill": 84, "price": 104},
            {"name": "XANTARES", "position": "Rifler", "skill": 90, "price": 100},
            {"name": "soulfly", "position": "Rifler", "skill": 82, "price": 106},
            {"name": "Wicadia", "position": "Rifler", "skill": 88, "price": 82}
        ]
    },
    {
        "name": "HEROIC",
        "budget": 1050,
        "players": [
            {"name": "Alkaren", "position": "AWPer", "skill": 86, "price": 112},
            {"name": "nilo", "position": "IGL", "skill": 85, "price": 104},
            {"name": "susp", "position": "Rifler", "skill": 85, "price": 100},
            {"name": "xfl0ud", "position": "Rifler", "skill": 84, "price": 106},
            {"name": "Chr1zN", "position": "Rifler", "skill": 82, "price": 82}
        ]
    },
    {
        "name": "B8",
        "budget": 1050,
        "players": [
            {"name": "s1zzi", "position": "AWPer", "skill": 84, "price": 112},
            {"name": "npl", "position": "IGL", "skill": 85, "price": 104},
            {"name": "kensizor", "position": "Rifler", "skill": 88, "price": 100},
            {"name": "alex666", "position": "Rifler", "skill": 83, "price": 106},
            {"name": "esenthial", "position": "Rifler", "skill": 84, "price": 82}
        ]
    },
    {
        "name": "GamerLegion",
        "budget": 1050,
        "players": [
            {"name": "hypex", "position": "AWPer", "skill": 84, "price": 112},
            {"name": "Snax", "position": "IGL", "skill": 80, "price": 104},
            {"name": "REZ", "position": "Rifler", "skill": 83, "price": 100},
            {"name": "Tauson", "position": "Rifler", "skill": 83, "price": 106},
            {"name": "PR", "position": "Rifler", "skill": 85, "price": 82}
        ]
    },
    {
        "name": "NRG",
        "budget": 1050,
        "players": [
            {"name": "oSee", "position": "AWPer", "skill": 77, "price": 112},
            {"name": "Grim", "position": "IGL", "skill": 80, "price": 104},
            {"name": "br0", "position": "Rifler", "skill": 78, "price": 100},
            {"name": "nitr0", "position": "Rifler", "skill": 76, "price": 106},
            {"name": "Sonic", "position": "Rifler", "skill": 77, "price": 82}
        ]
    },
    {
        "name": "Legacy",
        "budget": 1050,
        "players": [
            {"name": "saadzin", "position": "AWPer", "skill": 78, "price": 112},
            {"name": "dumau", "position": "IGL", "skill": 81, "price": 104},
            {"name": "arT", "position": "Rifler", "skill": 78, "price": 100},
            {"name": "latto", "position": "Rifler", "skill": 80, "price": 106},
            {"name": "n1ssim", "position": "Rifler", "skill": 79, "price": 82}
        ]
    },
    {
        "name": "3DMAX",
        "budget": 1050,
        "players": [
            {"name": "Maka", "position": "AWPer", "skill": 84, "price": 112},
            {"name": "Graviti", "position": "IGL", "skill": 83, "price": 104},
            {"name": "misutaaa", "position": "Rifler", "skill": 81, "price": 100},
            {"name": "Lucky", "position": "Rifler", "skill": 83, "price": 106},
            {"name": "Ex3rcice", "position": "Rifler", "skill": 85, "price": 82}
        ]
    },
    {
        "name": "paiN",
        "budget": 1050,
        "players": [
            {"name": "snow", "position": "AWPer", "skill": 75, "price": 112},
            {"name": "biguzera", "position": "IGL", "skill": 77, "price": 104},
            {"name": "vsm", "position": "Rifler", "skill": 77, "price": 100},
            {"name": "piriajr", "position": "Rifler", "skill": 73, "price": 106},
            {"name": "nqz", "position": "Rifler", "skill": 74, "price": 82}
        ]
    }
]

with open("teams.json", "w", encoding="utf-8") as f:
    json.dump(teams_data, f, ensure_ascii=False, indent=4)
