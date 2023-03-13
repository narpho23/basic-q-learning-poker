""""
def randomPlayerBet():
    select random action from ACTIONS 

    case 1: action == fold
    if there is no outstanding bet from the opponent, treat as check
    else, end round and award all chips in the pot to the opponent 

    case 2: action == check/call 
    if there is no outstanding bet from the opponent:
        if the opponent already acted, move to next stage of the round
        else, do not bet, move to opponent's turn to act 
    else (i.e. there is an outstanding bet from the opponent):
        match the bet and move to next stage of the round

    case 3: action == raise 
    if we have reached the limit of raises for this round, move to next stage
    else, raise in a single increment of the allowed amount 
""" 

""""
def smartPlayerBet():
    pre-flop: 
        perform a weighted coin flip based on the 2-card hand strength (via pokereval library calculation) 
        for example, if the value is 0.87, we select a random number between 0 and 1 and compare
        if the number is greater, we call or raise; else, fold or check 

    flop, turn, river: 
        perform a weighted coin flip based on the 5-card hand strength (via treys library calculation) 
        for example, if the evaluation of percentage rank among all hands is 0.87, we select a random number between 0 and 1 and compare
        if the number is greater, we call or raise; else, fold or check 

    # if at any time a raise is suggested but we have hit the limit, call/check and continue the round 
""" 