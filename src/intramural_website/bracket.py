import math

def create_bracket(seeds):
    if len(seeds) < 2:
        return []

    # Find the next power of 2 atop of numTeams
    bracket_size = 2 ** math.ceil(math.log2(len(seeds)))
    byes = bracket_size - len(seeds)
    # If two teams 1 vs 2
    positions = [1,2]

    # Otherwise
    while len(positions) < bracket_size:
        next_size = len(positions) * 2
        new_positions = []

        # Iterate through existing positions
        for seed in positions:
            new_positions.append(seed)
            new_positions.append(next_size+1-seed) # This makes it so teams 1 and 2 can only meet in the final
        positions = new_positions

    seeded_teams = {team['seed']: team for team in seeds}
    matchups = []

    # Iterate every 2
    for i in range(0, bracket_size, 2):
        seed1 = positions[i]
        seed2 = positions[i+1]

        team1 = seeded_teams.get(seed1)
        team2 = seeded_teams.get(seed2)

        matchups.append({
            'team1': team1,
            'team2': team2,
            'score1': None,
            'score2': None,
            'winner': team1 or team2 if team1 is None or team2 is None else None,
            'bye': team1 is None or team2 is None
        })
    return matchups


def make_tournament(seeds):
    rounds = [create_bracket(seeds)]

    while len(rounds[-1]) > 1:
        previous = rounds[-1]
        next_round = []

        for i in range(0, len(previous), 2):
            m1, m2 = previous[i], previous[i + 1]
            next_round.append({
                # bye teams advance automatically and everything else stays TBD
                'team1': m1['winner'] if m1['bye'] else None,
                'team2': m2['winner'] if m2['bye'] else None,
                'score1': None,
                'score2': None,
                'winner': None,
                'bye': False
            })

        rounds.append(next_round)

    return rounds


def calculate_seeds(teams, matches):
    standings = {}
    for team in teams:
        standings[team['teamID']] = {
            'teamName': team['teamName'],
            'wins': 0,
            'ties': 0,
            'losses': 0,
            'points': 0,
            'pointsScored': 0,
            'pointsAllowed': 0,
            'pointDifferential': 0
        }
    for match in matches:
        score1 = match['score1']
        score2 = match['score2']

        if score1 is None or score2 is None:
            continue

        team1 = match['team1']
        team2 = match['team2']

        standings[team1]['pointsScored'] += score1
        standings[team1]['pointsAllowed'] += score2
        standings[team2]['pointsScored'] += score2
        standings[team2]['pointsAllowed'] += score1

        standings[team1]['pointDifferential'] += score1 - score2
        standings[team2]['pointDifferential'] += score2 - score1

        if score1 > score2:
            standings[team1]['wins'] += 1
            standings[team1]['points'] += 1
            standings[team2]['losses'] += 1

        elif score2 > score1:
            standings[team2]['wins'] += 1
            standings[team2]['points'] += 1
            standings[team1]['losses'] += 1

        else:
            standings[team1]['ties'] += 1
            standings[team2]['ties'] += 1
            standings[team1]['points'] += 0.5
            standings[team2]['points'] += 0.5

    # negatives on the team make it descending order so the highest point team is first!
    # First sort by points, then numWins...
    teams_ordered = sorted(standings.values(), key=lambda team: 
        (-team['points'],-team['wins'],team['losses'],-team['pointDifferential'],-team['pointsScored'],team['teamName']))
    
    # add the seed to the dict
    for index, team in enumerate(teams_ordered):
        team['seed'] = index + 1
    return teams_ordered