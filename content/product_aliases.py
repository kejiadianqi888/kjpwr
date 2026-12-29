# -*- coding: utf-8 -*-
"""产品别名表：用于产品详情页 title / description / H1 副标 / 别名区块 / JSON-LD alternateName。
别名来源：客户实际搜索与行业口语叫法（变周波、静变、周波转换器等），与 news 中同类别名文章互链。
"""

ALIASES = {
    "50-60hz-converter": ["变周波电源", "周波转换器", "周波变频电源", "频率转换器", "频率转换电源", "Hz转换器", "50Hz变60Hz装置"],
    "variable-frequency-power": ["静变电源", "静止式变频电源", "变压变频器", "变频变压电源", "可调频电源", "程控变频电源"],
    "frequency-transformer": ["变频变压器电源", "变频变压器组", "50Hz转60Hz变压器"],
    "frequency-voltage-stabilizer": ["交流稳压电源", "稳频稳压器", "恒频稳压电源"],
    "shore-power": ["岸电箱", "船舶岸电电源", "码头岸电装置", "岸电变频器"],
    "pd-free-test-power": ["无局放电源", "局放试验电源", "局部放电试验电源"],
    "adjustable-freq-voltage": ["调频调压电源", "调压调频电源"],
    "400hz-medium-frequency": ["400Hz静变电源", "中频静变电源", "航空地面电源", "115V400Hz电源"],
}

ALIASES_EN = {
    "50-60hz-converter": ["frequency converter 60Hz to 50Hz", "50Hz to 60Hz converter", "Hz converter"],
    "variable-frequency-power": ["static frequency converter", "variable frequency power supply", "programmable AC power source"],
    "frequency-transformer": ["variable frequency transformer", "50Hz to 60Hz transformer"],
    "frequency-voltage-stabilizer": ["AC voltage stabilizer", "frequency voltage stabilizer"],
    "shore-power": ["shore power converter", "ship shore power supply", "6kV shore power converter"],
    "pd-free-test-power": ["PD-free test power supply", "partial discharge test power source"],
    "adjustable-freq-voltage": ["adjustable frequency voltage power supply", "variable voltage variable frequency source"],
    "400hz-medium-frequency": ["400Hz ground power unit", "400Hz static converter", "115V 400Hz power supply"],
}
