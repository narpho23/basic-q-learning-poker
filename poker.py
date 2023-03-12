from treys import Deck, Evaluator
from treys import Card as treys_Card
from random import randint
from pokereval.card import Card as pokereval_Card
from pokereval.hand_evaluator import HandEvaluator
from itertools import combinations
from time import time
"""for char in '23456789TJQKA':
    for suit in "shdc":
        s = char + suit
        card = Card.new(s)
        print(Card.int_to_pretty_str(card))
        print(Card.get_rank_int(card))
        print(Card.get_suit_int(card))"""
"""results = [0, 0, 0]
evaluator = Evaluator()
for i in range(1000000):
    if i % 100000 == 0:
        print(i)
        print(results)
    deck = Deck()
    hand1 = deck.draw(2)
    hand2 = deck.draw(2)
    board = deck.draw(5)
    p1_score = evaluator.evaluate(board, hand1)
    p2_score = evaluator.evaluate(board, hand2)
    if p1_score > p2_score:
        results[0] += 1
    elif p2_score > p1_score:
        results[1] += 1
    else:
        results[2] += 1
        # hands = [hand1, hand2]
        # Card.print_pretty_cards(board + hand1)
        # Card.print_pretty_cards(board + hand2)
        # evaluator.hand_summary(board, hands)
print(results)
# print(deck)
"""

# able to get list of cards in deck via: deck_lst = deck.cards
# NOT a deep copy, so will update as deck updates!

#card = treys_Card.new("Ac")
#print(treys_Card.get_suit_int(card))
#print(treys_Card.get_rank_int(card))
# board = [Card.new('Ah'), Card.new('Kd'), Card.new('Jc')]
# hand = [Card.new('Qs'), Card.new('Th')]

ACTIONS = ['fold', 'call/check', 'raise']
# states =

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
        #print(elem, curr_hole_val)
        if curr_hole_val > best_hole_val:
            best_hole_val = curr_hole_val
            best_hole = elem
    # convert to treys
    best_hand = pokerEval_to_treys_hand(best_hole)
    return best_hand

"""def best_hole_cards(hand):
    # convert to pokerEval
    pE_hand = []
    for card in hand:
        r = treys_Card.get_rank_int(card)
        s = treys_Card.get_suit_int(card)
        pE_hand.append(pokereval_Card(treys_to_pokerEval_ranks[r], treys_to_pokerEval_suits[s]))
    # get every 2-hand combination
    testing_p1_hole = combinations(pE_hand, 2)
    # find the best 2-hand combination
    best_hole_val = 0
    best_hole = None
    for i, elem in enumerate(testing_p1_hole):
        curr_hole_val = HandEvaluator.evaluate_hand(elem, [])
        #print(elem, curr_hole_val)
        if curr_hole_val > best_hole_val:
            best_hole_val = curr_hole_val
            best_hole = elem
    # convert to treys
    best_hand = []
    for elem in best_hole:
        r = elem.RANK_TO_STRING[elem.rank]
        s = elem.SUIT_TO_STRING[elem.suit]
        best_hand.append(treys_Card.new(r+s))
    return best_hand"""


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

def main():
    iters = 10000
    maxRounds = 100
    p1_bank, p2_bank = 1000, 1000
    raise_amount = 100
    raise_limit = 3
    blindPlayer = 0
    win_count = [0, 0, 0]
    win_count_pE = [0, 0, 0]
    avg_time_pE = 0
    avg_time_t = 0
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
        pE_hand1 = treys_to_pokerEval_hand(p1_hole)
        pE_hand2 = treys_to_pokerEval_hand(p2_hole)
        pE_board = treys_to_pokerEval_hand(board)
        start = time()
        p1_score = HandEvaluator.evaluate_hand(pE_hand1, pE_board)
        p2_score = HandEvaluator.evaluate_hand(pE_hand2, pE_board)
        avg_time_pE += time() - start
        if p1_score > p2_score:
            win_count_pE[0] += 1
        elif p1_score < p2_score:
            win_count_pE[1] += 1
        else:
            win_count_pE[2] += 1
        start = time()
        p1_score = evaluator.evaluate(board, p1_hole)
        p2_score = evaluator.evaluate(board, p2_hole)
        avg_time_t += time() - start
        if p1_score < p2_score:
            win_count[0] += 1
        elif p1_score > p2_score:
            win_count[1] += 1
        else:
            win_count[2] += 1
    print(win_count, avg_time_t/iters)
    print(win_count_pE, avg_time_pE/iters)
    """for i in range(iters):
        numRounds = 1
        while p1_bank != 0 or p2_bank != 0 or maxRounds != numRounds:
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
            numRounds += 1
            break
        if p1_bank > p2_bank:
            win_count[0] += 1
        elif p1_bank < p2_bank:
            win_count[1] += 1
        else:
            win_count[2] += 1"""



main()
# pokereval code
"""hole = [pokereval_Card(3, 1), pokereval_Card(2, 4)]
board = []
score = HandEvaluator.evaluate_hand(hole, board)
print(score)"""