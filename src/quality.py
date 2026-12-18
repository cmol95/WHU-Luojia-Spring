"""Per-shot render budgets for the revised edit."""
REVIEW={3:(96,.022),4:(86,.021),7:(74,.028),8:(84,.024),16:(80,.025),
        28:(112,.020),36:(68,.028),37:(72,.028),40:(70,.026),
        43:(84,.024),44:(91,.021),52:(82,.024)}
def budget(c,w):
    if w in (1920,3840) and c.number in REVIEW:return REVIEW[c.number][0]
    if w>=3840:
        # Match the final maximum sample count for each individual shot.
        if c.number in {9,10,15,24,25,*range(36,45)}:return 44
        return {1:36,2:32,3:28,6:32,11:96,14:33,18:48,19:24,26:34,29:34,33:36,34:44}.get(c.number,42)
    target={1:36,2:32,3:28,4:26,5:28,6:32,8:26,10:32,11:38,12:26,13:27,14:33,15:30,16:30,18:28,20:32,
            21:32,23:28,25:32,26:34,28:26,29:34,30:26,31:26,32:27,33:36,34:44,41:26,43:28,44:29,45:34,46:26,52:27}
    return target.get(c.number,24)
