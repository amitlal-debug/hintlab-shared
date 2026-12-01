contract TokenTimelockVault {
    mapping(address => TimeDeposit) internal userDeposits;

    struct TimeDeposit {
        uint unlockTimestamp;
        uint lockedAmount;
    }

    function releasableAmount(address _user) public view returns (uint256) {
        TimeDeposit storage deposit = userDeposits[_user];
        if (block.timestamp >= deposit.unlockTimestamp) {
            return deposit.lockedAmount;
        }
    }
}