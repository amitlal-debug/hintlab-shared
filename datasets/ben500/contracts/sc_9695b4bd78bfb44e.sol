contract TMTGBaseToken {
    uint256 public openingTime;

    struct Investor {
        uint256 investmentLimit;
    }

    mapping(address => Investor) public investorDetails;

     
    function _calculateTimeLimit() internal view returns (uint256) {
        uint256 currentTimestamp = block.timestamp;
        uint256 elapsedTime = currentTimestamp - openingTime;
        uint256 result = elapsedTime / (31 days);
        return result;
    }
}