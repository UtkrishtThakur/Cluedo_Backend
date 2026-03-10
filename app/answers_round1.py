# Static source of truth for Round 1 answers and points.
# NO DATABASE, NO SECRETS.
# Values are normalized (lowercase, trimmed) before comparison.

ANSWERS = {
    1: {
        "CONFIRM_EVENT": {"value": "yes", "points": 5}, # Hypothetical example
        "IDENTIFY_USER": {"value": "rishab sen", "points": 7},
        "IDENTIFY_DIRECTORY": {"value": "/designs/neuroband/v4/core", "points": 6},
        "IDENTIFY_TRANSFER_METHOD": {"value": "vpn tunnel + external host", "points": 7},
    },
    2: {
        # PLACEHOLDERS - User must fill these in
        "CHECK_TIMELINE": {"value": "placeholder__fill_me_in", "points": 10},
        "DETECT_ANOMALY": {"value": "placeholder__fill_me_in", "points": 10},
        "IDENTIFY_EDITOR": {"value": "placeholder__fill_me_in", "points": 10},
    },
    3: {
         "CHECK_SHUTDOWN_LOGIC": {"value": "placeholder__fill_me_in", "points": 10},
         "CHECK_LOG_SUPPRESSION": {"value": "placeholder__fill_me_in", "points": 10},
         "COMPARE_RISK": {"value": "placeholder__fill_me_in", "points": 10},
    },
    4: {
         "IDENTIFY_FIRMWARE": {"value": "placeholder__fill_me_in", "points": 10},
         "CHECK_SHUTDOWN_EVENT": {"value": "placeholder__fill_me_in", "points": 10},
         "MATCH_TIMESTAMP": {"value": "placeholder__fill_me_in", "points": 10},
    },
    5: {
         "CHECK_EXIT_EVENT": {"value": "placeholder__fill_me_in", "points": 10},
         "IDENTIFY_DESTINATION": {"value": "placeholder__fill_me_in", "points": 10},
         "DEFINE_PROTOCOL": {"value": "placeholder__fill_me_in", "points": 10},
    }
}
