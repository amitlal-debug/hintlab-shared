contract TMTGBaseToken {
    uint256 public launchTimestamp;   

    struct Investor {   
        uint256 investmentLimit;   
    }

    mapping(address => Investor) public investorRegistry;   

     
    function _calculateTimeLimit() internal view returns (uint256) {   
        uint256 currentTimestamp = block.timestamp;   
        uint256 elapsedTime = currentTimestamp - launchTimestamp;   
        uint256 timePeriods = elapsedTime / 31 days;   
        return timePeriods;
    }
}