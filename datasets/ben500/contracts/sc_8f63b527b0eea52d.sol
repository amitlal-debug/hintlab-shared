contract JackPot {
    uint[] public playerContributions;
    address[] public players;

    struct Victory {
        address victor;
        uint winTime;
        uint playerContribution;
        uint prizeAmount;
    }

    Victory[] public recentVictories;
    uint victoryHistoryLimit;

    function recordVictory(uint winnerIndex, uint prize) internal {
        if(recentVictories.length < victoryHistoryLimit) {
            recentVictories.length++;
        }
        recentVictories[recentVictories.length - 1] = Victory(
            players[winnerIndex],
            block.timestamp,
            playerContributions[winnerIndex],
            prize
        );
    }
}