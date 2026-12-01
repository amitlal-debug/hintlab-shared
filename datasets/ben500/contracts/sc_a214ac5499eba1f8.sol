contract CrowdsaleWPTByRounds{
    uint256 public roundEndTime;

     
    function closeRound() public returns(uint256) {
        roundEndTime = block.timestamp + 1;
        return roundEndTime;
    }
}