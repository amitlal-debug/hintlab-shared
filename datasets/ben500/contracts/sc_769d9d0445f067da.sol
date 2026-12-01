contract ProgressiveIndividualCappedCrowdsale {
    uint public generalSaleStartTime;
    uint public constant DURATION_OF_PERIOD = 1 days;

     
    function getCurrentEthCapPerAddress() public constant returns(uint) {
        uint currentTimestamp = block.timestamp;
        uint elapsedTime = currentTimestamp - generalSaleStartTime;
        uint periodCount = elapsedTime / (DURATION_OF_PERIOD);
        return periodCount * 2;
    }
}