import sys
import time
import numpy as np
import math
import itertools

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
    rank = treys_Card.STR_RANKS.index(str[0])
    suit = 'shdc'.index(str[1])
    return (13*suit) + rank


def qAgentDiscard(hand, pol, ep):
    coin = random.random()
    if coin > ep:
        discard = hand.pop(randint(0, 2))
    else:
        state = determineState(None, -1, hand, None, None)
        # print(state)
        discard = hand.pop(int(pol[state]))
    return hand, discard


def pre_flop(deck, pol, ep):
    hand1, discard = qAgentDiscard(deck.draw(3), pol, ep)
    # hand1 = deck.draw(2)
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
                return True, False, num_raises + 1, counter, False
            else:     # here we want to double add (we are increasing the bet)
                return True, True, num_raises + 1, counter, False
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
    # list(itertools.combinations(list(range(52)), 3))
    # uses combinatorial number system
    # print(combo)
    index_lst = [treys_to_idx(card) for card in combo]
    index_lst.sort(reverse=True)
    return int(sum([math.comb(n, len(index_lst) - i) for i, n in enumerate(index_lst)]))


def determineState(stateRef, round, hand, discard, isCheck):
    state = 0
    if round >= 0:
        state += sum(stateRef[:round + 1])
        if round == 0:  # pre-flop bet
            state += 2 * 3 * combination2Index(hand)
            state += 2 * discard
            if isCheck:
                state += 1
        elif round == 1:    # flop bet
            state += 2 * 6 * combination2Index(hand)
            state += 2 * discard
            if isCheck:
                state += 1
        elif round == 2:    # turn bet
            state += 2 * 7 * combination2Index(hand)
            state += 2 * discard
            if isCheck:
                state += 1
        elif round == 3:    # river bet
            state += 2 * combination2Index(hand)
            if isCheck:
                state += 1
        else:
            raise Exception("invalid int for round: must be in interval [-1, 3]")
    else:   # discard
        state += combination2Index(hand)
    return state


def qAgentBet(isCheck, num_raises, raise_limit, counter, round, hand, discard, stateRef,
              board, pol, ep):
    coin = random.random()
    fullHand = list(hand) + list(board) + [discard]
    fullHand.sort()
    discardIdx = fullHand.index(discard)
    state = determineState(stateRef, round, fullHand, discardIdx, isCheck)
    if coin > ep:
        action = random.choice(ACTIONS)
        if action == "raise" and num_raises >= raise_limit:
            action = "call/check"
    else:
        action = ACTIONS[int(pol[state])]
    return actionInstruct(action, isCheck, num_raises, raise_limit, counter), state, action


def bet(raise_amount, raise_limit, p1_hole, p2_hole, board, order, score, bets, win_count, round, discard, stateRef,
        pol, ep, ep_decay):
    numRaises = 0
    isCheck = True
    first = order
    playerTurn = first
    gameOver = False
    noFirstMove = True
    counter = 0
    moves = []
    while counter < 2:
        # print(counter)
        state = 0
        action = 0
        reward = 0
        state_p = state
        nextPlayer = (playerTurn + 1) % 2
        if playerTurn == 0:
            (isCheck, isRaise, numRaises, counter, gameOver), state, action = qAgentBet(isCheck, numRaises, raise_limit,
                                                                                       counter, round, p1_hole, discard,
                                                                                       stateRef, board, pol, ep)
            # ep *= ep_decay
            action = ACTIONS.index(action)
        else:
            isCheck, isRaise, numRaises, counter, gameOver = randomPlayerBet(isCheck, numRaises, raise_limit, counter)

        if gameOver:  # player folds
            score[playerTurn] -= bets[playerTurn]
            score[nextPlayer] += bets[playerTurn]  # winner keeps their own bets and takes opponent's bets
            win_count[nextPlayer] += 1
            if playerTurn == 0:
                moves.append((state, action, sum(bets), -1))
            break
        if not isCheck:  # if not isCheck, then a bet has been made, and you can only call/raise/fold
            bets[first] += raise_amount
            reward -= raise_amount
        if isRaise:
            bets[first] += raise_amount
            reward -= raise_amount
        if noFirstMove and not isCheck: # i.e. first player raised
            counter += 1    # to account for the fact we don't count raise as a "move"
            noFirstMove = False
            state_p = state - 1     # move out of check state
        if playerTurn == 0:
            moves.append((state, action, reward, state_p))
        playerTurn = nextPlayer
    # print("finished")
    return gameOver, ep, moves


def qUpdate(Q, lr, d, s, a, r, s_p):
    # print(s)
    # print(a)
    if s_p > 0:
        Q[s, a] += lr * (r + d * max(Q[s_p, :]) - Q[s, a])
    else:   # terminal state
        Q[s, a] += lr * (r - Q[s, a])
    return Q


def qUpdateMoves(Q, lr, d, moves):
    for i in range(len(moves)):
        s = moves[i][0]
        a = moves[i][1]
        r = moves[i][2]
        s_p = moves[i][3]
        if i < len(moves) - 1 or s_p == -1:
            Q = qUpdate(Q, lr, d, s, a, r, s_p)
    return Q


def playGame(raise_amount, raise_limit, evaluator, win_count, score, order, pol, ep, ep_decay, stateRef, Q, lr, d):
    # blindPlayer = blindPlayer % 2
    deck = Deck()
    if order == 0:  # in heads up texas holdem, half blind goes to second player
        bets = [raise_amount, 0.5 * raise_amount]
    else:
        bets = [0.5 * raise_amount, raise_amount]

    p1_hole, p2_hole, discard = pre_flop(deck, pol, ep)
    # ep *= ep_decay

    # betting pre-flop
    gameOver, ep, moves = bet(raise_amount, raise_limit, p1_hole, p2_hole, [], order, score, bets, win_count, 0,
                       discard, stateRef, pol, ep, ep_decay)
    Q = qUpdateMoves(Q, lr, d, moves)
    if gameOver:
        return  # just stop, everything else is updated
    # print(moves)
    board = flop(deck)
    Q = qUpdate(Q, lr, d, moves[-1][0], moves[-1][1], moves[-1][2], determineState(stateRef, 1, p1_hole, discard, True))
    # betting flop
    gameOver, ep, moves = bet(raise_amount, raise_limit, p1_hole, p2_hole, [], order, score, bets, win_count, 1,
                       discard, stateRef, pol, ep, ep_decay)
    Q = qUpdateMoves(Q, lr, d, moves)
    if gameOver:
        return  # just stop, everything else is updated
    board += turn(deck)
    Q = qUpdate(Q, lr, d, moves[-1][0], moves[-1][1], moves[-1][2], determineState(stateRef, 2, p1_hole, discard, True))
    # betting turn
    gameOver, ep, moves = bet(raise_amount, raise_limit, p1_hole, p2_hole, [], order, score, bets, win_count, 2,
                       discard, stateRef, pol, ep, ep_decay)
    Q = qUpdateMoves(Q, lr, d, moves)
    if gameOver:
        return  # just stop, everything else is updated
    board += river(deck)
    Q = qUpdate(Q, lr, d, moves[-1][0], moves[-1][1], moves[-1][2], determineState(stateRef, 3, p1_hole, discard, True))
    # betting river
    gameOver, ep, moves = bet(raise_amount, raise_limit, p1_hole, p2_hole, [], order, score, bets, win_count, 3,
                       discard, stateRef, pol, ep, ep_decay)
    Q = qUpdateMoves(Q, lr, d, moves)
    if gameOver:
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

    # return ep


def main():
    start_total = time.time()
    epochs = 1000
    iters = 100000
    # win_count = [0, 0, 0]
    # score = [0, 0]
    evaluator = Evaluator()
    raise_amount = 1
    raise_limit = 3
    lr = 0.01
    d = 1
    NUM_CARDS = 52
    HOLE_SIZE = 3
    ACTION_SIZE = 3
    ep = 1
    ep_decay = 0.99

    """
    In pre-flop, we know our hand and the card we dropped, so we represent states
    with not just the two-card hand, but also the card we dropped. Thus, we have
    to have a state for each three-card hand, then multiply it by 3 since for each
    three-card hand, we can drop one to make one of three two-card hands. We also
    need to know if we are betting in the round. This will determine whether an
    action has a negative reward or not.
    
    The next rounds borrow some of the same ideas, but some changes are needed. 
    With the cards on the board, the number of combinations increases dramatically.
    Ideally, we would use a multinomial coefficient to group everything together
    (1 group for two hand card, 1 group for discarded card, 1 group for the 3-5
    cards on the table), but this would create an intractable number of combinations.
    So instead, we take the number of cards the agent knows and the amount of raise 
    into consideration. The agent won't know what cards are on the board. For what 
    it's worth, cards on the board are part of the agent's hand. If it were the ideal
    case, the agent would also know something about the opponent's hand, but in this
    case, they don't. We multiply these combinations by (1 + 2 + numCardsOnBoard)
    since we know that one of these cards must be discarded. That way, the agent
    knows at least one thing about the opponent: they don't have the discarded card.
    The exception to this is in the river round, since even that will create an 
    integer too large.
    """
    print("Initializing Q-matrix...")
    start = time.time()
    state_size_discard = math.comb(NUM_CARDS, HOLE_SIZE)
    # state_size_preflop = (1 + raise_limit) * 3 * math.comb(NUM_CARDS, 1 + 2)
    # state_size_flop = (1 + raise_limit) * (1 + 2 + 3) * math.comb(NUM_CARDS, 1 + 2 + 3)
    # state_size_turn = (1 + raise_limit) * (1 + 2 + 4) * math.comb(NUM_CARDS, 1 + 2 + 4)
    # state_size_river = (1 + raise_limit) * math.comb(NUM_CARDS, 1 + 2 + 5)

    state_size_preflop = 2 * 3 * math.comb(NUM_CARDS, 1 + 2)
    state_size_flop = 2 * (1 + 2 + 3) * math.comb(NUM_CARDS, 1 + 2 + 3)
    state_size_turn = 2 * (1 + 2 + 4) * math.comb(NUM_CARDS, 1 + 2 + 4)
    state_size_river = 2 * math.comb(NUM_CARDS, 1 + 2 + 5)

    # state_size_preflop = (1 + raise_limit) * math.comb(NUM_CARDS, 1 + 2)
    # state_size_flop = (1 + raise_limit) * math.comb(NUM_CARDS, 1 + 2 + 3)
    # state_size_turn = (1 + raise_limit) * math.comb(NUM_CARDS, 1 + 2 + 4)
    # state_size_river = (1 + raise_limit) * math.comb(NUM_CARDS, 1 + 2 + 5)

    Q_state_size = state_size_discard + state_size_preflop + state_size_flop + state_size_turn + \
                   state_size_river
    # print(Q_state_size)
    # while True:
    #     a = 1
    """
    The nice thing about our Q function is that the agent only has three possible
    actions for each state in every round, whether its discarding or betting. So,
    we can use one big Q matrix.
    """


    Q = np.zeros((Q_state_size, ACTION_SIZE))
    pol = np.random.randint(low=0, high=ACTION_SIZE, size=Q_state_size)

    # Q_discard = np.zeros((state_size_discard, ACTION_SIZE))
    # Q_preflop = np.zeros((state_size_preflop, ACTION_SIZE))
    # Q_flop = np.zeros((state_size_flop, ACTION_SIZE))
    # Q_turn = np.zeros((state_size_turn, ACTION_SIZE))
    # Q_river = np.zeros((state_size_river, ACTION_SIZE))
    #
    # pol_discard = np.random.randint(low=0, high=HOLE_SIZE, size=state_size_discard)
    # pol_preflop = np.random.randint(low=0, high=ACTION_SIZE, size=state_size_preflop)
    # pol_flop = np.random.randint(low=0, high=ACTION_SIZE, size=state_size_flop)
    # pol_turn = np.random.randint(low=0, high=ACTION_SIZE, size=state_size_turn)
    # pol_river = np.random.randint(low=0, high=ACTION_SIZE, size=state_size_river)



    stateRef = [state_size_discard, state_size_preflop, state_size_flop, state_size_turn]
    # print(state_size_river)
    # print(pol_flop[32432532])
    # while True:
    #     a = 1
    end = time.time()
    print("Finished intializing! Completed in: " + str(end - start) + " s")

    for e in range(epochs):
        win_count = [0, 0, 0]
        score = [0, 0]
        print("Beginning epoch " + str(e) + "...")
        print("epsilon factor: " + str(ep))
        for i in range(iters):
            # if i % 10000 == 0:
            #     print(f'iteration: {i + 1}')
            order = i % 2  # who goes first
            playGame(raise_amount, raise_limit, evaluator, win_count, score, order, pol, ep, ep_decay, stateRef, Q, lr, d)

        print("win_count: " + str(win_count))
        print("score: " + str(score))
        print("win percentage (including draws): " + str(round(100 * win_count[0] / sum(win_count))) + "%")
        print("win percentage (including draws): " + str(round(100 * win_count[0] / sum(win_count[:2]))) + "%")
        ep *= ep_decay
    # np.savetxt(outputfilename, pol, fmt='%i')

    end_total = time.time()
    print("Total time to process: " + str(end_total - start_total))

if __name__ == '__main__':
    main()