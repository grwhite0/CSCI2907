# Washington and Lee University Panhellenic Council Formal Recruitment Open House Round Scheduler
# Lela Ganske and Gaby White

import pulp as plp
import itertools
import csv
import math

source = open("PNM_Schedules_2026_Edited.csv", 'r', newline = "")
file = csv.reader(source)
next(file)

num_pnms = sum(1 for row in file)
target = math.ceil(num_pnms / 6)

council_ids = [i for i in range(1, num_pnms+1)]
houses = [i for i in range(1,7)]
parties = [i for i in range(1,7)]

matches = list(itertools.product(council_ids, houses))

prob = plp.LpProblem("Open_House_Scheduler", plp.LpMinimize)

vars = prob.add_variable_dict("x", (matches, parties), cat=plp.LpBinary)

# PNM does not visit any house more than once
for pnm, house in matches :                                                 # For every match
    one_house_all_parties  = [vars[(pnm,house),party] for party in parties] # A list of variables of that match at every round
    prob.addConstraint(plp.lpSum(one_house_all_parties) == 1)               # The sum of that list equals 1

# PNM does not visit more than one house at a time
for pnm in council_ids :
    for party in parties :
        all_houses_one_party = [vars[(pnm,house),party] for house in houses]
        prob.addConstraint(plp.lpSum(all_houses_one_party) == 1)

m = plp.LpVariable("Max_Deviation", lowBound = 0)

for house in houses:
    for party in parties:
        all_pnms_one_house_one_party = plp.lpSum(vars[(pnm, house), party] for pnm in council_ids)
        prob.addConstraint(m >= all_pnms_one_house_one_party - target)
        prob.addConstraint(m >= target - all_pnms_one_house_one_party)

prob.setObjective(m)

prob.solve()

chapters = ["Alpha Delta Pi", "Chi Omega", "Delta Society", "Kappa Alpha Theta", "Kappa Kappa Gamma", "Pi Beta Phi"]

schedule = {pnm: [None]*6 for pnm in council_ids}

for (pnm, house), party in vars:
    if vars[(pnm, house), party].varValue > 0.5:
        schedule[pnm][party-1] = chapters[house-1]

with open("Scheduled_Open_House_2.0.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Council ID"] + [f"Party {i}" for i in parties])
    for pnm in council_ids:
        writer.writerow([pnm] + schedule[pnm])

source.close()

print(plp.LpStatus[prob.status])
