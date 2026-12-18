"""S24, S38–42. A view of Songqing, the former Science Faculty, and the field."""
def take(c):
    if c.number==24:
        import sqsite
        return sqsite.take(c)
    if c.number==38:
        import science
        return science.take(c)
    import stadium
    return stadium.take(c)
