from treys import Deck, Evaluator
from treys import Card as treys_Card
from random import randint
from pokereval.card import Card as pokereval_Card
from pokereval.hand_evaluator import HandEvaluator
from itertools import combinations

import random

ACTIONS = ['fold', 'call/check', 'raise']

treys_to_pokerEval_ranks = {
    0: 2,
    1: 3,
    2: 4,
    3: 5,
    4: 6,
    5: 7,
    6: 8,
    7: 9,
    8: 10,
    9: 11,
    10: 12,
    11: 13,
    12: 14
}

pokerEval_to_treys_ranks = {y: x for x, y in treys_to_pokerEval_ranks.items()}

treys_to_pokerEval_suits = {
    1: 1,
    2: 2,
    4: 3,
    8: 4
}
pokerEval_to_treys_suits = {y: x for x, y in treys_to_pokerEval_suits.items()}

def treys_to_pokerEval_hand(hand):
    pE_hand = []
    for card in hand:
        r = treys_Card.get_rank_int(card)
        s = treys_Card.get_suit_int(card)
        pE_hand.append(pokereval_Card(treys_to_pokerEval_ranks[r], treys_to_pokerEval_suits[s]))
    return pE_hand

def pokerEval_to_treys_hand(hand):
    t_hand = []
    for elem in hand:
        r = elem.RANK_TO_STRING[elem.rank]
        s = elem.SUIT_TO_STRING[elem.suit]
        t_hand.append(treys_Card.new(r + s))
    return t_hand

def bet(blindPlayer, raise_amount, raise_limit, p1_hole, p1_bet, p1_policy, p2_hole, p2_bet, p2_policy, board):
    # enforce initial betting into the pot (pre-flop round only)
    pot = 0 if blindPlayer == 2 else 100
    pass

def best_hole_cards(hand):
    # convert to pokerEval
    pE_hand = treys_to_pokerEval_hand(hand)
    # get every 2-hand combination
    testing_p1_hole = combinations(pE_hand, 2)
    # find the best 2-hand combination
    best_hole_val = 0
    best_hole = None
    for i, elem in enumerate(testing_p1_hole):
        curr_hole_val = HandEvaluator.evaluate_hand(elem, [])
        # print(elem, curr_hole_val)
        if curr_hole_val > best_hole_val:
            best_hole_val = curr_hole_val
            best_hole = elem
    # convert to treys
    best_hand = pokerEval_to_treys_hand(best_hole)
    return best_hand


def pre_flop(deck):
    hand1 = best_hole_cards(deck.draw(3))
    # hand1 = deck.draw(2)
    hand2 = deck.draw(3)
    # hand2 is dumb player, only discards randomly
    hand2.pop(randint(0, 2))
    return hand1, hand2


def flop(deck):
    return deck.draw(3)

def turn(deck):
    return deck.draw(1)

def river(deck):
    return deck.draw(1)

def showdown():
    pass

def check(bet, num_raises, isLast):
    # if bet == 0, returns 0, adds nothing to pot
    if isLast:
        return bet, num_raises, True, False
    else:
        return bet, num_raises, False, False


"""
Returns: 
    - curent bet amount
    - the amount of raises made
    - whether the next player must act
    - whether the player folded and the game ends
"""
def performAction(action, bet, raise_amount, num_raises, raise_limit, isLast):
    if action == "fold":
        if bet == 0:
            return check(bet, num_raises, isLast)
        else:
            # end round and award all chips in the pot to the opponent
            return bet, num_raises, False, True
    elif action == "check/call":
        return check(bet, num_raises, isLast)
    elif action == "raise":
        if num_raises < raise_limit:
            bet += raise_amount
            num_raises += 1
            return bet, num_raises, False, False
        else:
            return 0, num_raises, True, False


def randomPlayerBet(bet, raise_amount, num_raises, raise_limit, isLast):
    action = random.choice(ACTIONS)
    return performAction(action, bet, raise_amount, num_raises, raise_limit, isLast)

### WORKING ON BELOW
"""
def smartPlayerBet(bet, raise_amount, num_raises, raise_limit, isLast, round, hand):
    if round == 0: # pre-flop
        # perform a weighted coin flip based on the 2-card hand strength (via pokereval library calculation)
        # for example, if the value is 0.87, we select a random number between 0 and 1 and compare
        strength = HandEvaluator.evaluate_hand(hand, [])
        coin = random.random()
        
        if strength > coin:
            action = "call/raise"
        else:
            action = "fold/check"

    else:
        perform a weighted coin flip based on the 5-card hand strength (via treys library calculation) 
        for example, if the evaluation of percentage rank among all hands is 0.87, we select a random number between 0 and 1 and compare
        if the number is greater, we call or raise; else, fold or check 
    # if at any time a raise is suggested but we have hit the limit, call/check and continue the round 
"""

def main():
    iters = 10000
    blindPlayer = 0
    win_count = [0, 0, 0]
    evaluator = Evaluator()
    for i in range(iters):
        print(f'iteration: {i+1}')
        blindPlayer = blindPlayer % 2
        deck = Deck()
        p1_hole, p2_hole = pre_flop(deck)
        # betting round
        board = flop(deck)
        # betting round
        board += turn(deck)
        # betting round
        board += river(deck)
        # betting round
        p1_score = evaluator.evaluate(board, p1_hole)
        p2_score = evaluator.evaluate(board, p2_hole)
        if p1_score < p2_score:
            win_count[0] += 1
        elif p1_score > p2_score:
            win_count[1] += 1
        else:
            win_count[2] += 1
    print(win_count)


main()