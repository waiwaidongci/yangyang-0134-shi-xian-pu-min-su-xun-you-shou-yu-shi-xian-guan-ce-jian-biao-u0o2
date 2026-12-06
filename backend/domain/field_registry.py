from types import MappingProxyType

REQUIRED = ("aisle_m", "platform_m")
OPTIONAL = ("rail_gap_m", "crowd_depth", "sign_rise_m", "ambient_lux")
PREDICTORS = REQUIRED + OPTIONAL
LABELS = MappingProxyType({
    "aisle_m": "通行带净宽（m）",
    "platform_m": "手语台离地高度（m）",
    "rail_gap_m": "观察点距栏线（m）",
    "crowd_depth": "观察者前方排数",
    "sign_rise_m": "标牌下缘离地高度（m）",
    "ambient_lux": "环境照度（lux）",
})
