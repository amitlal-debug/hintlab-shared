contract TimeBank {

     
    struct Account {
        uint withdrawalTimestamp;
    }

     
    mapping (address => Account) public accounts;

     
    function withdrawFunds() public {
        require(accounts[msg.sender].withdrawalTimestamp < block.timestamp);
        accounts[msg.sender].withdrawalTimestamp = 0;
        return;
    }
}