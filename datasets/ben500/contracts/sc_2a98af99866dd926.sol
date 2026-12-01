contract FreyrTokenLocker {

    uint256 public unlockTimestamp;

     
    function secondsRemaining() public constant returns (uint timeLeft) {
        if (block.timestamp < unlockTimestamp)
            return unlockTimestamp;
        else
            return 0;
    }
}