contract F3d {
     
    mapping(uint256 => RoundData) public rounds;

     
    uint256 public currentRound;

     
    struct RoundData {
        uint256 endTimestamp;   
    }

     
    function getRemainingTime() public view returns (uint256) {
        uint currentTime = block.timestamp;
        RoundData storage activeRound = rounds[currentRound];

        if (activeRound.endTimestamp <= currentTime) {
            return 0;
        } else {
            return activeRound.endTimestamp - currentTime;
        }
    }
}