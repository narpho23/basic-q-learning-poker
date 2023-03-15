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

# def bet(blindPlayer, raise_amount, raise_limit, p1_hole, p1_bet, p1_policy, p2_hole, p2_bet, p2_policy, board):
#     # enforce initial betting into the pot (pre-flop round only)
#     pot = 0 if blindPlayer == 2 else 100
#     pass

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

"""
Returns: 
    - isCheck, isRaise, numRaises, isLast, gameOver
"""
def actionInstruct(action, isCheck, num_raises, raise_limit, isLast):
    if action == "fold":
        if isCheck:
            return isCheck, False, num_raises, True, False
        else:
            # end round and award all chips in the pot to the opponent
            return isCheck, False, num_raises, True, True
    elif action == "call/check":
        return isCheck, False, num_raises, True, False
    elif action == "raise":
        if num_raises < raise_limit:    # if num_raises exceeds limits, will treat as check
            # num_raises += 1
            if isCheck:     # if no bets made thus far, we make isRaise false so we don't double add
                return True, False, num_raises + 1, False, False
            else:     # here we want to double add (we are increasing the bet)
                return True, True, num_raises + 1, False, False
        else:
            return isCheck, False, num_raises, True, False
    else:
        raise Exception("invalid action")


def randomPlayerBet(isCheck, num_raises, raise_limit, isLast):
    action = random.choice(ACTIONS)
    if action == "raise" and num_raises >= raise_limit:
        action = "call/check"
    return actionInstruct(action, isCheck, num_raises, raise_limit, isLast)


def smartPlayerBet(isCheck, num_raises, raise_limit, isLast, round, hand, board, evaluator):
    action = None
    if round == 0:  # pre-flop
        # perform a weighted coin flip based on the 2-card hand strength (via pokereval library calculation)
        # for example, if the value is 0.87, we select a random number between 0 and 1 and compare
        pE_hand = treys_to_pokerEval_hand(hand)
        pE_board = treys_to_pokerEval_hand(board)
        strength = HandEvaluator.evaluate_hand(pE_hand, pE_board)
        coin = random.random()
        if strength > coin: # call/raise
            pair_strength = HandEvaluator.evaluate_hand([pokereval_Card(2, 1), pokereval_Card(2, 2)], [])
            # NYU heuristics
            if strength >= pair_strength and num_raises < raise_limit:
                action = 'raise'
            # elif pot <= 2:
            #     action = "raise"
            # elif Outs >= 11:
            #     action = "raise"
            else:
                action = 'call/check'
        else:
            if strength < 0.1:
                action = 'fold'
            else:
                action = 'call/check'
    # if at any time a raise is suggested but we have hit the limit, call/check and continue the round
    else:   # all other rounds
        strength = evaluator.evaluate(board, hand)
        coin = random.randint(1, 7462)  # 1 strongest, 7462 weakest
        if strength < coin:  # call/raise
            pair_strength = HandEvaluator.evaluate_hand([pokereval_Card(2, 1), pokereval_Card(2, 2)], [])
            # NYU heuristics
            if strength >= pair_strength and num_raises < raise_limit:
                action = 'raise'
            # elif pot <= 2:
            #     action = "raise"
            # elif Outs >= 11:
            #     action = "raise"
            else:
                action = 'call/check'
        else:
            if strength > 6500:
                action = 'fold'
            else:
                action = 'call/check'
    return actionInstruct(action, isCheck, num_raises, raise_limit, isLast)


def bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score, bets, evaluator, win_count, round):
    numRaises = 0
    isLast = False
    isCheck = True
    first = order
    second = (order + 1) % 2
    playerTurn = first
    gameOver = False
    while not isLast:
        if playerTurn == 0:
            isCheck, isRaise, numRaises, isLast, gameOver = smartPlayerBet(isCheck, numRaises, raise_limit, isLast, round,
                                                                       p1_hole, board, evaluator)
        else:
            isCheck, isRaise, numRaises, isLast, gameOver = randomPlayerBet(isCheck, numRaises, raise_limit, isLast)
        playerTurn = (playerTurn + 1) % 2

        if gameOver:  # first player folds
            score[first] -= bets[first]
            score[second] += bets[first]  # winner keeps their own bets and takes opponent's bets
            win_count[second] += 1
            break
        if not isCheck:  # if not isCheck, then a bet has been made, and you can only call/raise/fold
            bets[first] += raise_amount
        if isRaise:
            bets[first] += raise_amount

        if gameOver:  # second player folds
            score[second] -= bets[second]
            score[first] += bets[second]  # winner keeps their own bets and takes opponent's bets
            win_count[first] += 1
            break
        if not isCheck:  # if not isCheck, then a bet has been made, and you can only call/raise/fold
            bets[second] += raise_amount
        if isRaise:
            bets[second] += raise_amount
    return gameOver


def playGame(raise_amount, raise_limit, evaluator, win_count, score, order):
    # blindPlayer = blindPlayer % 2
    deck = Deck()
    if order == 0:  # in heads up texas holdem, half blind goes to second player
        bets = [raise_amount, 0.5 * raise_amount]
    else:
        bets = [0.5 * raise_amount, raise_amount]

    p1_hole, p2_hole = pre_flop(deck)
    # betting pre-flop
    if bet(raise_amount, raise_limit, p1_hole, p2_hole, [], order, score, bets, evaluator, win_count, 0):
        return  # just stop, everything else is updated
    board = flop(deck)
    # betting flop
    if bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score, bets, evaluator, win_count, 1):
        return  # just stop, everything else is updated
    board += turn(deck)
    # betting turn
    if bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score, bets, evaluator, win_count, 2):
        return  # just stop, everything else is updated
    board += river(deck)
    # betting river
    if bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score, bets, evaluator, win_count, 3):
        return  # just stop, everything else is updated
    p1_score = evaluator.evaluate(p1_hole, board)
    p2_score = evaluator.evaluate(p2_hole, board)
    if p1_score < p2_score:
        win_count[0] += 1
        score[1] -= bets[1]
        score[0] += bets[1]
    elif p1_score > p2_score:
        win_count[1] += 1
        score[0] -= bets[0]
        score[1] += bets[0]
    else:
        win_count[2] += 1
        score[0] += sum(bets) / 2
        score[1] += sum(bets) / 2


def main():
    iters = 10000
    # blindPlayer = 0
    win_count = [0, 0, 0]
    score = [0, 0]
    evaluator = Evaluator()
    raise_amount = 1
    raise_limit = 3

    for i in range(iters):
        if i % 1000 == 0:
            print(f'iteration: {i+1}')
        order = i % 2   # who goes first
        playGame(raise_amount, raise_limit, evaluator, win_count, score, order)

    print("win_count: " + str(win_count))
    print("score: " + str(score))


main()