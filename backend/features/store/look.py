"""How a player looks everywhere (Phase 20): avatar, frame, entry effect. Kept tiny so matches, friends and boards can import it."""

DEFAULT_AVATAR = "av_robo"
AVATAR_IDS = {"av_topper", "av_scholar", "av_robo", "av_owl", "av_photon", "av_atom", "av_ninja", "av_rocket", "av_thunder", "av_crystal", "av_samurai", "av_ice",
              "av_phoenix", "av_dragon", "av_galaxy", "av_nova", "av_ruby", "av_emperor"}


def look_of(p: dict) -> dict:
    eq = p.get("equipped") or {}
    a = p.get("avatar")
    return {"avatar": a if a in AVATAR_IDS else DEFAULT_AVATAR, "frame": eq.get("frame"), "entry": eq.get("entry")}
