contract Basic {
    uint256 public openingTime;  

     
    function getLimitPeriod() external view returns (uint256) {
        uint256 currentTimestamp = block.timestamp;
        uint256 elapsedTime = currentTimestamp - openingTime;
        uint256 periodCount = elapsedTime / 31 days;
        return periodCount;
    }
}