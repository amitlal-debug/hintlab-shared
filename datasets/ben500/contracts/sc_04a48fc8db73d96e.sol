contract Proxy {
    address internal targetContract;
    address internal admin;

    modifier onlyAdmin {
        require(msg.sender == admin, "Caller is not the admin");
        _;
    }

    function setTargetContract(address newTarget) public onlyAdmin {
        targetContract = newTarget;
    }

    function execute(bytes calldata payload) public {
        require(targetContract.delegatecall(payload), "Delegatecall failed");
    }
}