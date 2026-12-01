contract ProgressiveIndividualCappedCrowdsale {
    uint public generalSaleStartTime;
    uint public constant DURATION_OF_PERIOD = 1 days;
    uint256 public baseEthLimitPerAddress;

     
    function getCurrentEthCapPerAddress() public constant returns(uint) {
        uint currentTimestamp = block.timestamp;
        uint elapsedTime = currentTimestamp - (generalSaleStartTime);
        uint currentPhase = elapsedTime / (DURATION_OF_PERIOD) + (1);
        return 2 ** currentPhase;
    }
}