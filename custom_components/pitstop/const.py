"""Constants for the Pitstop integration."""

DOMAIN = "pitstop"

CONF_URL = "url"
CONF_TOKEN = "token"

# The read API (the `ha-api` Edge Function). The production address is set when Home Assistant ships (Pitstop 1.3).
DEFAULT_URL = "https://ksqnrscsnzunzbvdwpjp.supabase.co/functions/v1/ha-api"

# Pitstop keeps the data in the cloud and the phone syncs it, so a few minutes is as fresh as it gets.
UPDATE_MINUTES = 15
# A connected car pushes every few minutes.
UPDATE_MINUTES_EV = 5

# The dashboard card is served by the integration itself, so there is no resource to add by hand.
CARD_URL = "/pitstop/pitstop-card.js"
CARD_VERSION = "0.4.4"

# What a write says while the account's Premium plan has lapsed (the data is not in the cloud then; it works again on renewal).
PREMIUM_OFF = "The Pitstop account is not on Premium, so nothing can be added right now. It works again after the plan is renewed."
