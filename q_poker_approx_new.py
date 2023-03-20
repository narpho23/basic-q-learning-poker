import sys
import time
import numpy as np
import math
import matplotlib.pyplot as plt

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



def treys_to_idx(card):
    str = treys_Card.int_to_str(card)
    # print(str)
    rank = treys_Card.STR_RANKS.index(str[0])
    suit = 'shdc'.index(str[1])
    return (13*suit) + rank


def qAgentDiscard(hand, param, ep):
    hand.sort()
    coin = random.random()
    if coin < ep:
        discard = hand.pop(randint(0, 2))
    else:
        state = determineState(hand, -1, [], -1, 0, True)
        # features = np.array([state + [i] for i in range(3)])
        discard = hand.pop(np.argmax(np.dot(param, state)))
    return hand, discard


def pre_flop(deck, pol, ep, evaluator, isSmart):
    hand1, discard = qAgentDiscard(deck.draw(3), pol, ep)
    # hand1 = deck.draw(2)
    if isSmart:
        hand2 = best_hole_cards(deck.draw(3))
    else:
        hand2 = deck.draw(3)
        # hand2 is dumb player, only discards randomly
        hand2.pop(randint(0, 2))
    return hand1, hand2, discard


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
def actionInstruct(action, isCheck, num_raises, raise_limit, counter):
    if action == "fold":
        if isCheck:
            return isCheck, False, num_raises, counter + 1, False
        else:
            # end round and award all chips in the pot to the opponent
            return isCheck, False, num_raises, counter + 1, True
    elif action == "call/check":
        return isCheck, False, num_raises, counter + 1, False
    elif action == "raise":
        if num_raises < raise_limit:    # if num_raises exceeds limits, will treat as check
            # num_raises += 1
            if isCheck:     # if no bets made thus far, we make isRaise false so we don't double add
                return False, False, num_raises + 1, counter, False
            else:     # here we want to double add (we are increasing the bet)
                return False, True, num_raises + 1, counter, False
        else:
            return isCheck, False, num_raises, counter + 1, False
    else:
        raise Exception("invalid action: \"" + str(action) + "\"")


def randomPlayerBet(isCheck, num_raises, raise_limit, counter):
    action = random.choice(ACTIONS)
    if action == "raise" and num_raises >= raise_limit:
        action = "call/check"
    return actionInstruct(action, isCheck, num_raises, raise_limit, counter)

def combination2Index(combo):
    # uses combinatorial number system
    index_lst = [treys_to_idx(card) for card in combo]
    index_lst.sort(reverse=True)
    return int(sum([math.comb(n, len(index_lst) - i) for i, n in enumerate(index_lst)]))


def determineState(hand, discard, board, round, totalBets, isCheck):
    if len(hand) > 0:
        handIdx = combination2Index(hand)
    else:
        handIdx = -1
    if len(board) > 0:
        boardIdx = combination2Index(board)
    else:
        boardIdx = -1
    if discard > 0:
        discardIdx = treys_to_idx(discard)
    else:
        discardIdx = -1
    isCheck = int(isCheck)
    return [handIdx, discardIdx, boardIdx, round, totalBets, int(isCheck)]


"""
hand
discard
board
round
total bets
isCheck
action
"""
def QAgentApproxAct(param, hand, discard, board, round, totalBets, isCheck, num_raises, raise_limit, counter, ep):
    state = determineState(hand, discard, board, round, totalBets, isCheck)
    features = np.array(state)
    actionIdx = np.argmax(np.dot(param, features))
    action = ACTIONS[actionIdx]
    if random.random() < ep:
        return [randomPlayerBet(isCheck, num_raises, raise_limit, counter), (state, actionIdx)]
    else:
        return [(actionInstruct(action, isCheck, num_raises, raise_limit, counter)), (state, actionIdx)]



def bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score, bets, win_count, round, discard,
        param, ep, totalBets, evaluator, isSmart):
    num_raises = 0
    isCheck = True
    first = order
    playerTurn = first
    gameOver = False
    noFirstMove = True
    counter = 0
    moves = []
    while counter < 2:
        state = None
        action = None
        reward = 0
        nextPlayer = (playerTurn + 1) % 2
        if playerTurn == 0:
            hand = p1_hole
            unpack = QAgentApproxAct(param, hand, discard, board, round, totalBets,isCheck, num_raises,
                                                                                raise_limit, counter, ep)
            isCheck, isRaise, numRaises, counter, gameOver = unpack[0]
            state, action = unpack[1]
        else:
            hand = p2_hole
            if isSmart:
                isCheck, isRaise, numRaises, counter, gameOver = smartPlayerBet(isCheck, num_raises, raise_limit,
                                                                                counter, round,
                                                                                p1_hole, board, evaluator)
            else:
                isCheck, isRaise, numRaises, counter, gameOver = randomPlayerBet(isCheck, num_raises, raise_limit, counter)

        if gameOver:  # player folds
            score[playerTurn] -= bets[playerTurn]
            score[nextPlayer] += bets[playerTurn]  # winner keeps their own bets and takes opponent's bets
            win_count[nextPlayer] += 1
            # if playerTurn == 0:
            #     moves.append((state, action, 0, determineState(hand, discard, board, 4, totalBets, isCheck)))
            # else:
            #     moves.append((state, action, sum(bets), determineState(hand, discard, board, 4, totalBets, isCheck)))
            break
        if not isCheck:  # if not isCheck, then a bet has been made, and you can only call/raise/fold
            bets[playerTurn] += raise_amount
            totalBets += 1
            reward -= raise_amount
        if isRaise:
            bets[playerTurn] += raise_amount
            totalBets += 1
            reward -= raise_amount
        if noFirstMove and not isCheck: # i.e. first player raised
            counter += 1    # to account for the fact we don't count raise as a "move"
            noFirstMove = False
            # state_p = state - 1     # move out of check state
        state_p = determineState(hand, discard, board, round, totalBets, isCheck)
        if playerTurn == 0:
            moves.append((state, action, reward, state_p)) # for last iteration, state_p is arbitrary
        playerTurn = nextPlayer
    return gameOver, ep, moves, num_raises, totalBets


def normalize(array):
    norm = np.linalg.norm(array)
    if norm != 0:
        return np.divide(array, norm)
    else:
        return array


def qUpdate(param, lr, d, s, a, r, s_p):
    s_norm = normalize(np.array(s))
    qSA = np.dot(param[a], s_norm)
    SAp = np.array(s_p)
    SAp_norm = normalize(SAp)
    qSAp = np.dot(param, SAp_norm)
    param += lr * (r + (d * max(qSAp)) - qSA) * s_norm


def qUpdateMoves(param, lr, d, moves):
    for i in range(len(moves)):
        s = moves[i][0]
        a = moves[i][1]
        r = moves[i][2]
        s_p = moves[i][3]
        # qUpdate(param, lr, d, s, a, r, s_p)
        if i < len(moves) - 1 or s_p[3] == 4:
            qUpdate(param, lr, d, s, a, r, s_p)
    # return Q


def smartPlayerBet(isCheck, num_raises, raise_limit, counter, round, hand, board, evaluator):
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
    return actionInstruct(action, isCheck, num_raises, raise_limit, counter)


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


def playGame(raise_amount, raise_limit, evaluator, win_count, score, order, param, ep, ep_decay, lr, d, isSmart):
    # blindPlayer = blindPlayer % 2
    deck = Deck()
    totalBets = 0
    if order == 0:  # in heads up texas holdem, half blind goes to second player
        bets = [raise_amount, 0.5 * raise_amount]
    else:
        bets = [0.5 * raise_amount, raise_amount]

    p1_hole, p2_hole, discard = pre_flop(deck, param, ep, evaluator, isSmart)

    total_bets = 0
    # betting pre-flop
    board = []
    gameOver, ep, moves, addBets, totalBets = bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score,
                                                  bets, win_count, 0, discard, param, ep, totalBets, evaluator, isSmart)
    qUpdateMoves(param, lr, d, moves)
    if gameOver:
        return  # just stop, everything else is updated

    board = flop(deck)
    total_bets += addBets * raise_amount
    s_p = determineState(p1_hole, discard, board, 1, totalBets, True)
    qUpdate(param, lr, d, moves[-1][0], moves[-1][1], moves[-1][2], s_p)

    # betting flop
    gameOver, ep, moves, addBets, totalBets = bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score,
                                                  bets, win_count, 1, discard, param, ep, totalBets, evaluator, isSmart)
    qUpdateMoves(param, lr, d, moves)
    if gameOver:
        return  # just stop, everything else is updated

    board += turn(deck)
    total_bets += addBets * raise_amount
    s_p = determineState(p1_hole, discard, board, 2, totalBets, True)
    qUpdate(param, lr, d, moves[-1][0], moves[-1][1], moves[-1][2], s_p)
    # betting turn
    gameOver, ep, moves, addBets, totalBets = bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score,
                                                  bets, win_count, 2, discard, param, ep, totalBets, evaluator, isSmart)
    qUpdateMoves(param, lr, d, moves)
    if gameOver:
        return  # just stop, everything else is updated

    board += river(deck)
    total_bets += addBets * raise_amount
    s_p = determineState(p1_hole, discard, board, 3, totalBets, True)
    qUpdate(param, lr, d, moves[-1][0], moves[-1][1], moves[-1][2], s_p)
    # betting river
    gameOver, ep, moves, addBets, totalBets = bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score,
                                                  bets, win_count, 3, discard, param, ep, totalBets, evaluator, isSmart)
    qUpdateMoves(param, lr, d, moves)
    if gameOver:
        return  # just stop, everything else is updated
    total_bets += addBets * raise_amount
    # s_p = determineState(p1_hole, discard, board, 4, totalBets, True)
    # qUpdate(param, lr, d, moves[-1][0], moves[-1][1], moves[-1][2], s_p)

    p1_score = evaluator.evaluate(p1_hole, board)
    p2_score = evaluator.evaluate(p2_hole, board)
    if p1_score < p2_score:
        win_count[0] += 1
        score[1] -= bets[1]
        score[0] += sum(bets)
        s_p = determineState(p1_hole, discard, board, 4, totalBets, True)
        qUpdate(param, lr, d, moves[-1][0], moves[-1][1], moves[-1][2] + sum(bets), s_p)
    elif p1_score > p2_score:
        win_count[1] += 1
        score[0] -= bets[0]
        score[1] += sum(bets)
        s_p = determineState(p1_hole, discard, board, 4, totalBets, True)
        qUpdate(param, lr, d, moves[-1][0], moves[-1][1], moves[-1][2], s_p)
    else:
        win_count[2] += 1
        score[0] += sum(bets) / 2
        score[1] += sum(bets) / 2
        s_p = determineState(p1_hole, discard, board, 4, totalBets, True)
        qUpdate(param, lr, d, moves[-1][0], moves[-1][1], moves[-1][2] + (sum(bets) / 2), s_p)


def graphData(p1avg, p2avg, opponent):
    if opponent == "random":
        op_label = "Random Agent"
    elif opponent == "smart":
        op_label = "Heuristic Agent"
    plt.plot(list(range(len(p1avg))), p1avg, label="Q-Agent")
    plt.plot(list(range(len(p2avg))), p2avg, label=op_label)
    plt.xlabel("Training run")
    plt.ylabel("Average Reward Over 100000 Games")
    plt.legend()
    plt.show()


def main():
    if len(sys.argv) != 2:
        raise Exception("specify random or smart")
    opponent = sys.argv[1]
    if opponent == "smart":
        isSmart = True
    else:
        isSmart = False

    start_total = time.time()
    batch = 500
    iters = 10000
    evaluator = Evaluator()
    raise_amount = 1
    raise_limit = 3
    lr = 0.001
    d = 1
    ep = 1
    ep_decay = 0.99
    """
    features:
        - three hand
        - discard
        - board
        - bets
        - round
        - check or call
    """
    stateLen = 6    # 6 state features
    """
    The nice thing about our Q function is that the agent only has three possible
    actions for each state in every round, whether its discarding or betting. So,
    we can use one big Q matrix.
    """
    param = np.random.rand(3, stateLen)

    bestAvg = -np.inf
    bestAvgDiff = -np.inf

    avgRewardP1 = []
    avgRewardP2 = []

    for e in range(batch):
        win_count = [0, 0, 0]
        score = [0, 0]
        print("Beginning epoch " + str(e) + "...")
        print("epsilon factor: " + str(ep))
        for i in range(iters):
            order = i % 2  # who goes first
            playGame(raise_amount, raise_limit, evaluator, win_count, score, order, param, ep, ep_decay, lr, d, isSmart)
        avg_score = [n / (iters + 1) for n in score]
        avgRewardP1.append(avg_score[0])
        avgRewardP2.append(avg_score[1])
        if avg_score[0] > bestAvg:
            print("New best average!")
            bestAvg = avg_score[0]
        print("average score: " + str(avg_score))
        avgDiff = avg_score[0] - avg_score[1]
        if avgDiff > bestAvgDiff:
            print("New average difference!")
            bestAvgDiff = avgDiff
        print("average score difference: " + str(avgDiff))
        ep *= ep_decay


    # plt.imshow(QHeat, cmap='hot', interpolation='nearest')
    # plt.show()

    end_total = time.time()
    print("Final scores:")
    print("-------------")
    print("Best average: " + str(bestAvg))
    print("Best average score difference: " + str(bestAvgDiff))

    graphData(avgRewardP1, avgRewardP2, opponent)

    print("Total time to process: " + str(end_total - start_total))

if __name__ == '__main__':
    main()