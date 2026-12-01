# Washington and Lee University Panhellenic Council Formal Recruitment S&P Round Scheduler
# Lela Ganske and Gaby White

import pulp as plp
import itertools
import csv

# Input should be a csv of information on potential new members where the first column is a unique Council ID
# We should change this to whatever you're actually going to upload to it, just a list of names with IDs?

source = open("PNM_Schedules_Edited.csv", 'r', newline = "")
file = csv.reader(source)
next(file)

council_ids = [i for i in range(1, sum(1 for row in file)+1)]
houses = [i for i in range(1,7)]
parties = [i for i in range(1,5)] # For the S&P round, there are four parties

# Can we count how many instances a sorority is listed and then divide by four and add like 5?
max_num = 50

matches = list(itertools.product(council_ids, houses)) # List of each combination of potential new member and house

prob = plp.LpProblem("Sisterhood_Scheduler", plp.LpMaximize)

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

# The number of PNMS at each house in each party is at most 50
for house in houses:
    for party in parties:
        all_pnms_one_house_one_party = [vars[(pnm,house),party] for pnm in council_ids]
        prob.addConstraint(plp.lpSum(all_pnms_one_house_one_party) <= max_num)

prob.solve()

chapters = ["Alpha Delta Pi", "Chi Omega", "Delta Society", "Kappa Alpha Theta", "Kappa Kappa Gamma", "Pi Beta Phi"]

with open("Scheduled_Open_House_2.0.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Council ID", "Party 1", "Party 2", "Party 3", "Party 4"])
    for (pnm,house), party in vars:
        if vars[(pnm,house), party].varValue > 0.5:
            writer.writerow([pnm, chapters[house-1], party])

source.close()
