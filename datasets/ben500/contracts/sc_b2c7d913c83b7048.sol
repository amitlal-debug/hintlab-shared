contract BitSongCrowdsale {
    uint256 public startTime;
    uint256 public endTime;
    uint256 public distributionPeriod;

    function initiateDistribution() external returns (uint256) {
        startTime = block.timestamp;
        endTime = startTime + distributionPeriod;
        return endTime;
    }
}