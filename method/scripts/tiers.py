"""Which dictionaries list an entry's pronunciation, and whether that flags it for the second look."""
US = ('gold', 'silver', 'moby', 'wikt', 'sayhow')      # gold and silver are Misaki's two files


def votes(e):
    """(sources that list this pronunciation, sources that list only others)."""
    yes = [s for s in US if s in e['agree'] and e['agree'][s][0] < .5 and e['agree'][s][1]]
    no = [s for s in US if s in e['agree'] and s not in yes]
    return yes, no


def reasons(e):
    yes, no = votes(e)
    return ['sources'] if no and not yes else []       # every source that has the word says something else
