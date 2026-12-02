def cost(request, public):
    """One credit for each participant of the study, so a study of 200 participants costs 200 credits."""
    return request["participants"]
