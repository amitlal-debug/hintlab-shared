contract TMTGBaseToken {
    uint256 public launchTimestamp;   

    struct Investor {   
        uint256 investmentLimit;   
    }

    mapping(address => Investor) public investorRecords;   

     
    function _calculateTimeLimit() internal view returns (uint256) {   
        uint256 currentTime = block.timestamp;   
        uint256 elapsedTime = currentTime - launchTimestamp;   
        uint256 timePeriods = elapsedTime / 31 days;   
        return timePeriods;
    }
}