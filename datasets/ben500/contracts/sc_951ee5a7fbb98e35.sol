contract TokenTimelockVault {
    mapping(address => TimeEnvoy) internal userVaults;

    struct TimeEnvoy {
        uint unlockTimestamp;  
        uint lockedAmount;     
    }

    function releasableAmount(address _user) public view returns (uint256) {
        TimeEnvoy storage userVault = userVaults[_user];
        if (block.timestamp >= userVault.unlockTimestamp) {
            return userVault.lockedAmount;
        }
    }
}