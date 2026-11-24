"""Label definitions for the 46 outputs of the Retina AI models.

The order of ``ALL_CODES`` MUST match the order used during training
(RFMiD-style multi-label layout: ``Disease_Risk`` followed by 45 conditions).
"""

ALL_CODES: list[str] = [
    "Disease_Risk", "DR", "ARMD", "MH", "DN", "MYA", "BRVO", "TSLN", "ERM", "LS",
    "MS", "CSR", "ODC", "CRVO", "TV", "AH", "ODP", "ODE", "ST", "AION", "PT",
    "RT", "RS", "CRS", "EDN", "RPEC", "MHL", "RP", "CWS", "CB", "ODPM", "PRH",
    "MNF", "HR", "CRAO", "TD", "CME", "PTCR", "CF", "VH", "MCA", "VS", "BRAO",
    "PLQ", "HPED", "CL",
]

FULL_NAMES: dict[str, str] = {
    "Disease_Risk": "Disease Risk",
    "DR": "Diabetic Retinopathy",
    "ARMD": "Age-Related Macular Degeneration",
    "MH": "Media Haze (Blurry View)",
    "DN": "Drusen (Retinal Waste)",
    "MYA": "Myopia (High Nearsightedness)",
    "BRVO": "Branch Retinal Vein Occlusion",
    "TSLN": "Tessellation (Thin Retina)",
    "ERM": "Epiretinal Membrane",
    "LS": "Laser Scars (Past Surgery)",
    "MS": "Macular Scars",
    "CSR": "Central Serous Retinopathy",
    "ODC": "Optic Disc Cupping",
    "CRVO": "Central Retinal Vein Occlusion",
    "TV": "Tortuous Vessels (Twisted Veins)",
    "AH": "Asteroid Hyalosis",
    "ODP": "Optic Disc Pallor",
    "ODE": "Optic Disc Edema (Swelling)",
    "ST": "Striae / Structural Change",
    "AION": "Ischemic Optic Neuropathy",
    "PT": "Parafoveal Telangiectasia",
    "RT": "Retinal Traction",
    "RS": "Retinitis",
    "CRS": "Chorioretinitis",
    "EDN": "Exudates",
    "RPEC": "RPE Changes",
    "MHL": "Macular Hole",
    "RP": "Retinitis Pigmentosa",
    "CWS": "Cotton Wool Spots",
    "CB": "Coloboma",
    "ODPM": "Optic Disc Pit",
    "PRH": "Preretinal Hemorrhage",
    "MNF": "Myelinated Nerve Fibers",
    "HR": "Hemorrhagic Retinopathy",
    "CRAO": "Central Retinal Artery Occlusion",
    "TD": "Tilted Disc",
    "CME": "Cystoid Macular Edema",
    "PTCR": "Choroidal Rupture",
    "CF": "Choroidal Folds",
    "VH": "Vitreous Hemorrhage",
    "MCA": "Macroaneurysm",
    "VS": "Vasculitis",
    "BRAO": "Branch Retinal Artery Occlusion",
    "PLQ": "Plaque",
    "HPED": "Hard Exudates",
    "CL": "Collaterals",
}

RISK_LABEL = FULL_NAMES["Disease_Risk"]

# Rare-disease specialists. The order is the output order of the specialist heads.
SNIPER_TARGETS: list[str] = ["AION", "TV", "ST", "CWS", "AH", "PT", "LS", "CF", "HR"]
SCAVENGER_TARGETS: list[str] = ["LS", "TV", "ST", "CWS", "AION"]
