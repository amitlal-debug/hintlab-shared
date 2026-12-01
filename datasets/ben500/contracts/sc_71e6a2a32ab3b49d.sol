contract DiceRoll {

    uint64 nextJackpotTimestamp;

     
    function createWinner() public {
        uint64 currentTime = uint64(block.timestamp);
        require(currentTime >= nextJackpotTimestamp, "Jackpot time not reached");
    }
}