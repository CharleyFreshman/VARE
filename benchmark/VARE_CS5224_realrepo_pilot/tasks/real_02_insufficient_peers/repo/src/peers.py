def peer_result(peers, min_size=5):
    if len(peers)<min_size:
        return {"benchmark":None,"gap_type":"NONE","is_flagged":False}
    return {"benchmark":{"median":sorted(peers)[len(peers)//2]},"gap_type":"performance_gap","is_flagged":False}
