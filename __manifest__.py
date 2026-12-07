{
    "name": "Real Estate",
    "depends": ["base", "mail"],
    "application": True,
    "data": [
        "security/ir.model.access.csv",
        "views/estate_property_views.xml",
        "data/estate_property_data.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "estate/static/src/css/estate_chatter.css",
        ],
    },
}
